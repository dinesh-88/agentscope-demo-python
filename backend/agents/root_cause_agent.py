from __future__ import annotations

from .llm import generate_structured_output
from .schemas import AgentSpan, RootCauseOutput


def run_root_cause_agent(trace: list[AgentSpan]) -> RootCauseOutput:
    failed = [s for s in trace if s.status in {"warning", "error"}]

    if failed:
        primary = failed[0]
        fallback = RootCauseOutput(
            root_cause=(
                f"{primary.agent} reported {primary.status} status based on output quality checks."
            ),
            failed_agent=primary.agent,
            impact="Final narrative may include unreliable statements.",
            confidence=0.86,
        )
    else:
        fallback = RootCauseOutput(
            root_cause="No critical failure detected across agent chain.",
            failed_agent="none",
            impact="Low impact. Pipeline outputs look internally consistent.",
            confidence=0.9,
        )

    llm_output = generate_structured_output(
        schema_model=RootCauseOutput,
        system_prompt=(
            "You are root_cause_agent. Analyze full pipeline spans to explain failures and impact. "
            "Choose exactly one failed_agent or 'none'."
        ),
        user_payload={"trace": [s.model_dump() for s in trace], "fallback": fallback.model_dump()},
    )

    return llm_output or fallback
