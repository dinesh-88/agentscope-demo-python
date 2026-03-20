from __future__ import annotations

import json
import re

from agents.llm import call_llm


_ORDER_RE = re.compile(r"#?(\d{3,})")
EXTRACTOR_SYSTEM_PROMPT = """You are Info Extractor Agent.
Extract structured fields from the user's support message.

Return strict JSON only:
{
  "user_name": "string",
  "order_id": "string",
  "issue_type": "string"
}

Rules:
- If data is missing, use "unknown".
- Keep order_id as a string.
"""


def extract_info(user_query: str, *, inject_invalid_json: bool = False) -> str:
    if inject_invalid_json:
        return "{ user_name: 'John', order_id: 5678 "

    try:
        return call_llm(
            EXTRACTOR_SYSTEM_PROMPT,
            f"User query: {user_query}",
            temperature=0.0,
        )
    except Exception:  # noqa: BLE001
        issue_type = "general"
        lowered = user_query.lower()
        if "refund" in lowered:
            issue_type = "refund"
        elif "broken" in lowered or "bug" in lowered:
            issue_type = "technical"
        elif "where" in lowered and "order" in lowered:
            issue_type = "tracking"

        match = _ORDER_RE.search(user_query)
        order_id = match.group(1) if match else "unknown"

        payload = {
            "user_name": "unknown",
            "order_id": order_id,
            "issue_type": issue_type,
        }
        return json.dumps(payload)


def validate_extractor_schema(raw: str) -> dict[str, str]:
    parsed = json.loads(raw)
    required = ("user_name", "order_id", "issue_type")
    for key in required:
        if key not in parsed or not isinstance(parsed[key], str):
            raise ValueError(f"missing_or_invalid_field:{key}")
    return parsed
