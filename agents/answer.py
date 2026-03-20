from __future__ import annotations

from agents.llm import call_llm

ANSWER_SYSTEM_PROMPT = """You are Answer Generator Agent.
Write a concise support response to the user.
Use provided intent, extracted fields, and tool result.
Do not output JSON.
"""


def generate_answer(
    *,
    intent: str,
    extracted_data: dict[str, str],
    tool_context: str,
) -> str:
    order_id = extracted_data.get("order_id", "unknown")
    issue_type = extracted_data.get("issue_type", "general")
    user_name = extracted_data.get("user_name", "unknown")

    user_prompt = (
        f"Intent: {intent}\n"
        f"user_name: {user_name}\n"
        f"order_id: {order_id}\n"
        f"issue_type: {issue_type}\n"
        f"tool_context: {tool_context}\n"
    )

    try:
        return call_llm(ANSWER_SYSTEM_PROMPT, user_prompt, temperature=0.2)
    except Exception:  # noqa: BLE001
        return (
            f"Intent: {intent}. "
            f"Order {order_id} is mapped to issue '{issue_type}'. "
            f"Reference: {tool_context}"
        )
