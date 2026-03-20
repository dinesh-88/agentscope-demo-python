import hashlib
import json
import os
import random
from typing import Any

from openai import OpenAI

ANALYZER_PROMPT = """You are AnalyzerAgent.
Read a noisy batch of profile snippets and produce a compact extraction plan.
Output plain text only.
"""

EXTRACTOR_PROMPT = """You are ExtractorAgent.
Convert the batch into strict JSON with this schema:
{
  "users": [
    {"name": "...", "age": <int|null>, "city": "..."}
  ]
}
No markdown. JSON only.
"""

CRITIC_PROMPT = """You are CriticAgent.
Review extracted JSON against the original batch.
Return corrected JSON using the same schema.
If uncertain, keep null values.
No markdown. JSON only.
"""


def _get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing OPENAI_API_KEY. Add it to your .env file.")
    return OpenAI(api_key=api_key)


def _extract_text(response: Any) -> str:
    if hasattr(response, "output_text") and response.output_text:
        return _normalize_output(response.output_text.strip())

    output = getattr(response, "output", None)
    if isinstance(output, list):
        chunks: list[str] = []
        for item in output:
            content = getattr(item, "content", None)
            if not isinstance(content, list):
                continue
            for part in content:
                text = getattr(part, "text", None)
                if text:
                    chunks.append(str(text))
        return _normalize_output("\n".join(chunks).strip())

    return _normalize_output(str(response).strip())


def _normalize_output(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 3 and lines[-1].strip() == "```":
            return "\n".join(lines[1:-1]).strip()
    return text


def _call_agent(system_prompt: str, user_prompt: str, temperature: float) -> str:
    client = _get_client()
    response = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
    )
    return _extract_text(response)


def _maybe_corrupt_final(raw_output: str, source_text: str) -> str:
    # Deterministic corruption so demo generates mixed quality traces.
    seed = int(hashlib.sha256(source_text.encode("utf-8")).hexdigest(), 16)
    r = random.Random(seed)
    mode = r.choice(["none", "truncate", "rename_key"])

    if mode == "none":
        return raw_output

    if mode == "truncate" and len(raw_output) > 5:
        return raw_output[:-r.randint(2, min(18, len(raw_output) - 1))]

    if mode == "rename_key":
        return raw_output.replace('"users"', '"profiles"', 1)

    return raw_output


def run_multi_agent_extraction(big_text: str) -> dict[str, str]:
    analysis = _call_agent(
        system_prompt=ANALYZER_PROMPT,
        user_prompt=f"Batch input:\n\n{big_text}",
        temperature=0.4,
    )

    extracted = _call_agent(
        system_prompt=EXTRACTOR_PROMPT,
        user_prompt=(
            "Use this analysis to extract data:\n\n"
            f"{analysis}\n\n"
            "Original batch:\n"
            f"{big_text}"
        ),
        temperature=0.2,
    )

    reviewed = _call_agent(
        system_prompt=CRITIC_PROMPT,
        user_prompt=(
            "Original batch:\n"
            f"{big_text}\n\n"
            "Extractor JSON:\n"
            f"{extracted}"
        ),
        temperature=0.3,
    )

    final_output = _maybe_corrupt_final(reviewed, big_text)

    return {
        "analysis": analysis,
        "extracted": extracted,
        "reviewed": reviewed,
        "final_output": final_output,
    }


def parse_final_output(output_text: str) -> tuple[bool, str]:
    try:
        parsed = json.loads(output_text)
    except json.JSONDecodeError:
        return False, "invalid_json"

    users = parsed.get("users")
    if not isinstance(users, list):
        return False, "missing_users"
    if not users:
        return False, "empty_users"

    for i, user in enumerate(users):
        if not isinstance(user, dict):
            return False, f"invalid_user_object:{i}"
        for key in ("name", "age", "city"):
            if key not in user:
                return False, f"missing_field:{key}@{i}"

    return True, "ok"
