from __future__ import annotations

import json
import os
from typing import Any, TypeVar

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

load_dotenv()

T = TypeVar("T", bound=BaseModel)


def _get_client() -> OpenAI | None:
    if not os.getenv("OPENAI_API_KEY"):
        return None
    return OpenAI()


def generate_structured_output(
    *,
    schema_model: type[T],
    system_prompt: str,
    user_payload: dict[str, Any],
) -> T | None:
    """Ask OpenAI for strict JSON matching the provided pydantic schema.

    Returns None when API key is absent or parsing fails.
    """
    client = _get_client()
    if client is None:
        return None

    schema = schema_model.model_json_schema()
    payload_json = json.dumps(user_payload, default=str)

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            temperature=0.2,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"{system_prompt}\n"
                        "Return only valid JSON. It must conform to this JSON schema: "
                        f"{json.dumps(schema)}"
                    ),
                },
                {
                    "role": "user",
                    "content": payload_json,
                },
            ],
        )
        text = response.choices[0].message.content or "{}"
        data = json.loads(text)
        return schema_model.model_validate(data)
    except Exception:
        return None
