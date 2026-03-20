# AgentScope Python Demo

A deterministic multi-agent AgentScope demo that produces both success and failure traces.

## What this demo does

The pipeline runs this chain for each scenario:

User Query -> Router Agent -> Info Extractor Agent -> Knowledge Tool -> Answer Generator -> Final Response

Each run is traced with spans:

- `run`
- `router` (`llm_call`)
- `extractor` (`llm_call`)
- `tool_call` (`tool`)
- `answer` (`llm_call`)

## Scenarios

1. `success_case`
- Input: `I want to refund my order #1234`
- Expected: success

2. `invalid_json_failure`
- Input: `My order 5678 is broken`
- Injection: malformed extractor JSON
- Expected insight/error: `SCHEMA_VALIDATION_ERROR`

3. `tool_failure_retry_latency`
- Input: `Where is my order?`
- Injection: slow tool + random failure + 3 retries
- Expected insights: `LATENCY_BOTTLENECK`, `RETRY_OVERHEAD`, `COST_SPIKE`

Optional:

4. `large_prompt_optional`
- Enable with `RUN_LARGE_PROMPT_SCENARIO=1`
- Expected insight/error: `PROMPT_TOO_LARGE`

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set required keys
export OPENAI_API_KEY="your_openai_api_key"
export AGENTSCOPE_API_KEY="your_agentscope_api_key"
export AGENTSCOPE_BASE_URL="https://api.agentscope.dev"
.venv/bin/python main.py
```

## Deterministic behavior

- Global seed: `random.seed(42)`
- Scenario-local seeds keep retries and latency behavior stable between runs.

## Project structure

- `main.py`: scenario runner, tracing, retries, insight generation
- `agents/router.py`: intent routing
- `agents/extractor.py`: structured extraction + schema validation
- `agents/tools.py`: simulated knowledge lookup with latency/failure
- `agents/answer.py`: final response generation
- `agentscope_demo_multi_agent.md`: original demo instructions

## Notes

- Tracing is enabled only when `AGENTSCOPE_API_KEY` is set.
- `OPENAI_API_KEY` is required for Router/Extractor/Answer LLM calls.
- `AGENTSCOPE_BASE_URL` defaults to `https://api.agentscope.ai` if not set.
- Without `AGENTSCOPE_API_KEY`, the script still runs and demonstrates local behavior (without trace upload).
