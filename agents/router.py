from __future__ import annotations

import json

from agents.llm import call_llm

ROUTER_SYSTEM_PROMPT = """You are Router Agent.
Classify the user message into one intent:
- refund
- faq
- technical

Return strict JSON only:
{
  "intent": "refund | faq | technical",
  "confidence": 0.00
}
"""


def _fallback_route(user_query: str) -> dict[str, float | str]:
    text = user_query.lower()
    if "refund" in text:
        return {"intent": "refund", "confidence": 0.92}
    if any(term in text for term in ("broken", "error", "issue", "bug")):
        return {"intent": "technical", "confidence": 0.89}
    return {"intent": "faq", "confidence": 0.84}


def route_intent(user_query: str) -> dict[str, float | str]:
    try:
        raw = call_llm(
            ROUTER_SYSTEM_PROMPT,
            f"User query: {user_query}",
            temperature=0.0,
        )
        parsed = json.loads(raw)
        intent = str(parsed.get("intent", "")).strip().lower()
        confidence = float(parsed.get("confidence", 0.0))
        if intent not in {"refund", "faq", "technical"}:
            raise ValueError("invalid_intent")
        confidence = min(1.0, max(0.0, confidence))
        return {"intent": intent, "confidence": round(confidence, 2)}
    except Exception:  # noqa: BLE001
        return _fallback_route(user_query)
