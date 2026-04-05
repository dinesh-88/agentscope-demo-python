# AI Data Analyst - Multi-Agent Pipeline (AgentScope Demo)

Full-stack demo with a five-agent backend pipeline, per-agent tracing spans, and a Next.js UI.

## Architecture

Backend agents run in sequence:

1. `ingestion_agent(file)`
2. `analysis_agent(data, prompt)`
3. `visualization_agent(analysis)`
4. `narrator_agent(analysis)`
5. `critic_agent(analysis)`

Each step emits a span:

```json
{
  "agent": "analysis_agent",
  "input": {},
  "output": {},
  "confidence": 0.87,
  "status": "success",
  "timestamp": "2026-04-05T10:00:00Z"
}
```

Spans are collected into an AgentScope-compatible trace envelope and keyed by `trace_id`.

## Frontend UX

- Upload CSV + question input
- Run progress bar with active agent stage
- Tracing mode switch:
  - SDK-native (`/analyze`)
  - Wrapped orchestration (`/analyze_wrapped`)
- Results page:
  - insights
  - charts
  - summary (critic warnings highlighted)
  - agent confidence panel
  - agent workflow graph
  - `Debug in AgentScope` button

## Project Structure

```text
/backend
  main.py
  pipeline.py
  tracing.py
  /agents
  /data
/frontend
  /app
  /components
  /public
```

## API

### `POST /analyze`

Multipart form:

- `file` (CSV)
- `prompt` (string)
- `simulate_failure` (boolean form field)

Also supports query flag: `?simulate_failure=true`

Tracing behavior:
- SDK-native multi-agent tracing (no explicit orchestration wrapper)

### `POST /analyze_wrapped`

Same input/output contract as `/analyze`.

Tracing behavior:
- Explicit single parent orchestration run via `observe_run(...)`
- Useful for comparing trace topology against SDK-native mode

Response:

```json
{
  "insights": [],
  "summary": "",
  "charts": [],
  "trace_id": "",
  "debug_url": "",
  "critic_issues": [],
  "agent_confidence": {},
  "comparison": null
}
```

### `GET /trace/{trace_id}`

Returns full trace envelope (for debugging/dev tooling).

## Failure Simulation

When `simulate_failure=true`:

- `ingestion_agent` may drop a random column
- `analysis_agent` may inject a hallucinated correlation
- `critic_agent` flags reliability issues

## Run Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload --port 8000
```

Required in `backend/.env` for tracing:

- `AGENTSCOPE_API_KEY=...`
- `AGENTSCOPE_BASE_URL=...` (optional, defaults to `https://api.agentscope.ai`)

## Run Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open `http://localhost:3000`.

## Sample CSV

- `backend/data/sample_revenue.csv`
- `frontend/public/sample_revenue.csv`

Columns: `date`, `revenue`, `region`
