# 📦 AgentScope Demo — Multi-Agent Example

## 🎯 Goal
Create a demo that:
- shows successful execution
- triggers failures
- generates insights (errors, latency, retries, cost)

---

## 🧠 Workflow

User Query →
Router Agent →
Info Extractor Agent →
Knowledge Tool →
Answer Generator →
Final Response

---

## 🤖 Agents

### Router Agent
- Classifies intent
- Output:
{
  "intent": "refund | faq | technical",
  "confidence": 0.92
}

---

### Info Extractor Agent
- Extracts structured data
- Output (STRICT JSON):
{
  "user_name": "string",
  "order_id": "string",
  "issue_type": "string"
}

---

### Answer Generator Agent
- Generates final response
- Can call tool

---

## 🔧 Tool

search_docs(query: str) -> str

- Simulates knowledge base lookup
- Can be slow or fail

---

## 🔥 Scenarios

### 1. Success Case

Input:
"I want to refund my order #1234"

Behavior:
- Valid JSON
- Tool succeeds
- Fast response

Result:
✔ No major issues

---

### 2. Invalid JSON Failure

Input:
"My order 5678 is broken"

Inject:
return "{ user_name: 'John', order_id: 5678 "

Result:
❌ SCHEMA_VALIDATION_ERROR
High severity insight triggered

---

### 3. Tool Failure + Retry + Latency

Input:
"Where is my order?"

Inject:
- Slow tool (sleep 2–3s)
- Random tool failure
- Retry logic (3 attempts)

Result:
🐢 LATENCY_BOTTLENECK  
🔁 RETRY_OVERHEAD  
💸 COST_SPIKE  

---

### 4. Large Prompt (Optional)

Inject:
context = "..." * 50000

Result:
⚠️ PROMPT_TOO_LARGE

---

## 🧱 Implementation

### main.py

- Enable tracing
- Run all scenarios sequentially

Pseudo:

trace.auto()

run_success_case()
run_invalid_json_case()
run_tool_failure_case()

---

### agents/router.py
- Returns intent

---

### agents/extractor.py
- Returns valid JSON or broken JSON

---

### agents/tools.py
- Simulates latency + failure

---

## 🔁 Span Structure

run
 ├── router (llm_call)
 ├── extractor (llm_call)
 ├── tool_call (tool)
 └── answer (llm_call)

---

## 🎯 Expected Insights

- Invalid JSON → schema error
- Slow tool → latency insight
- Retries → retry overhead
- Large prompt → token overflow

---

## 🧪 Deterministic Behavior

Use:
random.seed(42)

---

## 🚀 Demo Outcome

User sees:
- multiple runs
- mixed success + failure
- clear insights
- realistic debugging flow

---

## ✅ Success Criteria

- At least 1 successful run
- At least 2 failing runs
- Insights triggered automatically
- Search works on errors
- Trace visualization meaningful
