from __future__ import annotations

import os
from datetime import datetime, timezone
from uuid import uuid4

from agents import AgentSpan

_TRACE_STORE: dict[str, dict] = {}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def make_span(
    *,
    agent: str,
    input_data: dict,
    output_data: dict,
    confidence: float,
    status: str,
) -> AgentSpan:
    return AgentSpan(
        agent=agent,
        input=input_data,
        output=output_data,
        confidence=max(0.0, min(1.0, confidence)),
        status=status,  # type: ignore[arg-type]
        timestamp=utc_now_iso(),
    )


def build_agentscope_trace(spans: list[AgentSpan], metadata: dict | None = None) -> tuple[str, dict]:
    trace_id = str(uuid4())
    envelope = {
        "trace_id": trace_id,
        "framework": "agentscope-compatible",
        "created_at": utc_now_iso(),
        "metadata": metadata or {},
        "spans": [span.model_dump() for span in spans],
    }
    _TRACE_STORE[trace_id] = envelope
    return trace_id, envelope


def get_trace(trace_id: str) -> dict | None:
    return _TRACE_STORE.get(trace_id)


def get_debug_url(trace_id: str) -> str:
    base = os.getenv("AGENTSCOPE_BASE_URL", "https://api.agentscope.dev")
    return f"{base.rstrip('/')}/traces/{trace_id}"
