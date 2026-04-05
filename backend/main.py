from __future__ import annotations

import io
import os
from typing import Any

import pandas as pd
from agentscope.instrumentation import auto_instrument
from agentscope.run import observe_run
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from pipeline import run_pipeline
from tracing import get_trace

DEFAULT_AGENTSCOPE_BASE_URL = "https://api.agentscope.ai"

load_dotenv()

app = FastAPI(title="AI Data Analyst - Multi-Agent Pipeline")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_LAST_RUN: dict[str, Any] | None = None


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


@app.on_event("startup")
async def on_startup() -> None:
    setup_tracing()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


async def _execute_analysis(
    *,
    file: UploadFile,
    prompt: str,
    simulate_failure: bool,
    simulate_failure_query: bool | None,
    wrap_orchestration: bool,
) -> dict[str, Any]:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")

    content = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(content))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse CSV: {exc}") from exc

    effective_simulate_failure = (
        simulate_failure_query if simulate_failure_query is not None else simulate_failure
    )
    orchestration_mode = "wrapped" if wrap_orchestration else "sdk_native"

    if wrap_orchestration:
        with observe_run(
            "ai-data-analyst-orchestration",
            agent_name="pipeline_orchestrator",
            metadata={
                "simulate_failure": effective_simulate_failure,
                "file_name": file.filename,
                "prompt_chars": len(prompt),
            },
        ):
            response, trace = run_pipeline(
                df=df,
                prompt=prompt,
                simulate_failure=effective_simulate_failure,
            )
    else:
        response, trace = run_pipeline(
            df=df,
            prompt=prompt,
            simulate_failure=effective_simulate_failure,
        )

    global _LAST_RUN
    current = response.model_dump()
    current["debug_url"] = trace.get("debug_url")

    comparison = None
    if _LAST_RUN is not None:
        comparison = {
            "previous_trace_id": _LAST_RUN.get("trace_id"),
            "insight_count_delta": len(current["insights"]) - len(_LAST_RUN.get("insights", [])),
            "summary_changed": current["summary"] != _LAST_RUN.get("summary"),
        }

    _LAST_RUN = current

    return {
        "insights": current["insights"],
        "summary": current["summary"],
        "charts": current["charts"],
        "trace_id": current["trace_id"],
        "debug_url": current["debug_url"],
        "critic_issues": current["critic_issues"],
        "agent_confidence": current["agent_confidence"],
        "comparison": comparison,
        "orchestration_mode": orchestration_mode,
    }


@app.post("/analyze")
async def analyze(
    file: UploadFile = File(...),
    prompt: str = Form(...),
    simulate_failure: bool = Form(False),
    simulate_failure_query: bool | None = Query(default=None, alias="simulate_failure"),
) -> dict[str, Any]:
    return await _execute_analysis(
        file=file,
        prompt=prompt,
        simulate_failure=simulate_failure,
        simulate_failure_query=simulate_failure_query,
        wrap_orchestration=False,
    )


@app.post("/analyze_wrapped")
async def analyze_wrapped(
    file: UploadFile = File(...),
    prompt: str = Form(...),
    simulate_failure: bool = Form(False),
    simulate_failure_query: bool | None = Query(default=None, alias="simulate_failure"),
) -> dict[str, Any]:
    return await _execute_analysis(
        file=file,
        prompt=prompt,
        simulate_failure=simulate_failure,
        simulate_failure_query=simulate_failure_query,
        wrap_orchestration=True,
    )


@app.get("/trace/{trace_id}")
def trace_by_id(trace_id: str) -> dict[str, Any]:
    trace = get_trace(trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="trace_id not found")
    return trace
