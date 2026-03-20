import json
import os
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone

from dotenv import load_dotenv

DEFAULT_AGENTSCOPE_BASE_URL = "https://api.agentscope.ai"


def main() -> None:
    load_dotenv(dotenv_path=".env", override=True)

    base_url = (os.getenv("AGENTSCOPE_BASE_URL") or DEFAULT_AGENTSCOPE_BASE_URL).rstrip("/")
    api_key = (os.getenv("AGENTSCOPE_API_KEY") or "").strip()

    if not api_key:
        raise RuntimeError("Missing AGENTSCOPE_API_KEY in .env")

    run_id = str(uuid.uuid4())
    payload = {
        "run": {
            "id": run_id,
            "project_id": "default",
            "organization_id": None,
            "workflow_name": "auth-check",
            "agent_name": "auth-check",
            "status": "success",
            "started_at": datetime.now(timezone.utc).isoformat(),
            "ended_at": datetime.now(timezone.utc).isoformat(),
            "total_input_tokens": 0,
            "total_output_tokens": 0,
            "total_tokens": 0,
            "total_cost_usd": 0.0,
        },
        "spans": [],
        "artifacts": [],
    }

    request = urllib.request.Request(
        f"{base_url}/v1/ingest",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "X-AgentScope-API-Key": api_key,
        },
        method="POST",
    )

    print(f"Base URL: {base_url}")
    print(f"Probe run id: {run_id}")

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            print(f"Auth check: PASS (HTTP {response.status})")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        print(f"Auth check: FAIL (HTTP {exc.code})")
        print(f"Response: {body[:300]}")
        raise SystemExit(1)
    except Exception as exc:  # noqa: BLE001
        print(f"Auth check: ERROR ({type(exc).__name__}) {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
