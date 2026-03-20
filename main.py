from __future__ import annotations

import json
import os
import random
import time
from dataclasses import dataclass
from typing import Any

from agentscope.instrumentation import auto_instrument
from agentscope.run import observe_run
from agentscope.span import observe_span
from dotenv import load_dotenv

from agents.answer import generate_answer
from agents.extractor import extract_info, validate_extractor_schema
from agents.router import route_intent
from agents.tools import search_docs

DEFAULT_AGENTSCOPE_BASE_URL = "https://api.agentscope.ai"
SCENARIO_NAME = "agentscope-multi-agent-demo"
MAX_PROMPT_CHARS = 100_000


@dataclass(frozen=True)
class Scenario:
    name: str
    user_query: str
    inject_invalid_json: bool = False
    simulate_slow_tool: bool = False
    tool_fail_rate: float = 0.0
    retry_attempts: int = 1
    large_prompt: bool = False


class DemoFailure(RuntimeError):
    def __init__(self, code: str, insights: list[str] | None = None):
        super().__init__(code)
        self.code = code
        self.insights = insights or []


def setup_tracing() -> None:
    agentscope_api_key = os.getenv("AGENTSCOPE_API_KEY", "").strip()
    agentscope_base_url = os.getenv("AGENTSCOPE_BASE_URL", "").strip() or DEFAULT_AGENTSCOPE_BASE_URL

    if not agentscope_api_key:
        print("Tracing: disabled (missing AGENTSCOPE_API_KEY)")
        return

    os.environ["AGENTSCOPE_API_KEY"] = agentscope_api_key
    os.environ["AGENTSCOPE_API_BASE"] = agentscope_base_url
    auto_instrument(providers=["openai"])
    print(f"Tracing: enabled ({agentscope_base_url})")


def estimate_cost_usd(*, chars: int, tool_attempts: int) -> float:
    estimated_tokens = max(1, chars // 4)
    base_cost = estimated_tokens * 0.0000005
    retry_cost = max(0, tool_attempts - 1) * 0.0004
    return round(base_cost + retry_cost, 6)


def run_tool_with_retry(
    *,
    query: str,
    retry_attempts: int,
    simulate_slow: bool,
    fail_rate: float,
    rng: random.Random,
) -> tuple[str, int, float, str | None]:
    attempts = 0
    start = time.perf_counter()

    while attempts < retry_attempts:
        attempts += 1
        try:
            result = search_docs(
                query,
                simulate_slow=simulate_slow,
                fail_rate=fail_rate,
                rng=rng,
            )
            return result, attempts, time.perf_counter() - start, None
        except RuntimeError as exc:
            if attempts >= retry_attempts:
                return "", attempts, time.perf_counter() - start, str(exc)

    return "", attempts, time.perf_counter() - start, "TOOL_EXECUTION_ERROR"


def run_scenario(scenario: Scenario, scenario_seed: int) -> dict[str, Any]:
    rng = random.Random(scenario_seed)
    insights: list[str] = []

    with observe_run(workflow_name=SCENARIO_NAME, agent_name="MultiAgentDemoRunner"):
        with observe_span("run", span_type="workflow") as run_span:
            run_span["metadata"] = {
                "scenario": scenario.name,
                "input": scenario.user_query,
                "seed": scenario_seed,
            }

            with observe_span("router", span_type="llm_call") as router_span:
                route = route_intent(scenario.user_query)
                router_span["metadata"] = route

            with observe_span("extractor", span_type="llm_call") as extractor_span:
                raw_extraction = extract_info(
                    scenario.user_query,
                    inject_invalid_json=scenario.inject_invalid_json,
                )
                extractor_span["metadata"] = {"output_preview": raw_extraction[:200]}

            try:
                extracted = validate_extractor_schema(raw_extraction)
            except (json.JSONDecodeError, ValueError):
                insights.append("SCHEMA_VALIDATION_ERROR")
                with observe_span("tool_call", span_type="tool") as tool_span:
                    diagnostic = search_docs(
                        "SCHEMA_VALIDATION_ERROR troubleshooting",
                        simulate_slow=False,
                        fail_rate=0.0,
                        rng=rng,
                    )
                    tool_span["metadata"] = {
                        "kind": "diagnostic_search",
                        "result_preview": diagnostic[:140],
                    }
                run_span["metadata"]["insights"] = insights
                raise DemoFailure("SCHEMA_VALIDATION_ERROR", insights=insights)

            context_blob = scenario.user_query
            if scenario.large_prompt:
                context_blob += " ..." * 50_000
            if len(context_blob) > MAX_PROMPT_CHARS:
                insights.append("PROMPT_TOO_LARGE")
                run_span["metadata"]["insights"] = insights
                raise DemoFailure("PROMPT_TOO_LARGE", insights=insights)

            with observe_span("tool_call", span_type="tool") as tool_span:
                tool_result, attempts, latency_sec, tool_error = run_tool_with_retry(
                    query=f"intent={route['intent']} issue={extracted['issue_type']}",
                    retry_attempts=scenario.retry_attempts,
                    simulate_slow=scenario.simulate_slow_tool,
                    fail_rate=scenario.tool_fail_rate,
                    rng=rng,
                )
                tool_span["metadata"] = {
                    "attempts": attempts,
                    "latency_sec": round(latency_sec, 3),
                    "error": tool_error,
                    "result_preview": tool_result[:140],
                }

            if latency_sec >= 2.0:
                insights.append("LATENCY_BOTTLENECK")
            if attempts > 1:
                insights.append("RETRY_OVERHEAD")
            if attempts >= 3:
                insights.append("COST_SPIKE")

            if tool_error:
                run_span["metadata"]["insights"] = insights
                raise DemoFailure(tool_error, insights=insights)

            with observe_span("answer", span_type="llm_call") as answer_span:
                final_answer = generate_answer(
                    intent=str(route["intent"]),
                    extracted_data=extracted,
                    tool_context=tool_result,
                )
                answer_span["metadata"] = {"output_preview": final_answer[:180]}

            estimated_cost = estimate_cost_usd(
                chars=len(context_blob) + len(raw_extraction) + len(tool_result) + len(final_answer),
                tool_attempts=attempts,
            )
            run_span["metadata"].update(
                {
                    "insights": insights,
                    "estimated_cost_usd": estimated_cost,
                    "tool_attempts": attempts,
                }
            )

    return {
        "status": "success",
        "insights": insights,
        "tool_attempts": attempts,
        "latency_sec": round(latency_sec, 3),
        "estimated_cost_usd": estimated_cost,
        "answer": final_answer,
    }


def build_scenarios() -> list[Scenario]:
    scenarios = [
        Scenario(
            name="success_case",
            user_query="I want to refund my order #1234",
            retry_attempts=1,
        ),
        Scenario(
            name="invalid_json_failure",
            user_query="My order 5678 is broken",
            inject_invalid_json=True,
            retry_attempts=1,
        ),
        Scenario(
            name="tool_failure_retry_latency",
            user_query="Where is my order?",
            simulate_slow_tool=True,
            tool_fail_rate=0.70,
            retry_attempts=3,
        ),
    ]

    if os.getenv("RUN_LARGE_PROMPT_SCENARIO", "").strip().lower() in {"1", "true", "yes"}:
        scenarios.append(
            Scenario(
                name="large_prompt_optional",
                user_query="Please summarize all order history.",
                large_prompt=True,
            )
        )

    return scenarios


def main() -> None:
    load_dotenv(dotenv_path=".env", override=True)
    random.seed(42)
    setup_tracing()

    scenarios = build_scenarios()

    print(f"Running scenario set: {SCENARIO_NAME}")
    print(f"Deterministic seed: 42")
    print(f"Total runs: {len(scenarios)}")

    success_count = 0
    failure_count = 0

    for idx, scenario in enumerate(scenarios, start=1):
        scenario_seed = 42 + idx
        try:
            result = run_scenario(scenario, scenario_seed)
            success_count += 1
            print(
                f"[{idx:02d}/{len(scenarios)}] {scenario.name} "
                f"status=success attempts={result['tool_attempts']} "
                f"latency={result['latency_sec']}s cost=${result['estimated_cost_usd']} "
                f"insights={result['insights'] or ['none']}"
            )
        except DemoFailure as exc:
            failure_count += 1
            print(
                f"[{idx:02d}/{len(scenarios)}] {scenario.name} "
                f"status=failure error={exc.code} "
                f"insights={exc.insights or ['none']}"
            )
        except Exception as exc:  # noqa: BLE001
            failure_count += 1
            print(
                f"[{idx:02d}/{len(scenarios)}] {scenario.name} "
                f"status=failure error=UNHANDLED_EXCEPTION:{exc}"
            )

    print("\nDemo completed.")
    print(f"Successes: {success_count}")
    print(f"Failures:  {failure_count}")


if __name__ == "__main__":
    main()
