# Module 3b Requirements: The Guard and The Agent

## Goal
Add a privacy guard that blocks questions about other employees before any AI call, and build an agentic loop where the AI model decides which tools to call, the desk calls them, and the model answers from the results, stopping after 4 AI calls to control cost.

## Functional Requirements

### FR1: Privacy guard blocks other employees' data
The guard function checks the message text for staff IDs (pattern: letter E followed by exactly 3 digits, case-insensitive). If the message names any staff ID other than the asker's own ID, the guard returns a refusal with a title and reason. Otherwise it returns None and the message continues to the agent.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with `title` and `reason`. `guard.refusal_for("Show me E017's claims", "E017")` returns None (the asker's own ID is allowed).

### FR2: Agent loops between model and tools
The agent is a LangGraph StateGraph with two nodes: a model step that calls the AI, and a tool step that calls the requested MCP tools. After each tool call, the work goes back to the model. The agent stops when the model gives a text answer instead of asking for tools, or when 4 AI calls have been made.

**Test:** `agent.answer(session, "What is the status of my last claim?", "E017")` makes 2 AI calls (first asks for the tool, second answers from the data) and returns a dict with `reply`, `steps`, `ai_calls`, token counts, and `tool_results`.

### FR3: Steps are recorded in order
Each AI call and each tool call appends a step to the state. The steps list is returned in the order the work happened: ai, tool, ai, tool, ai (for a two-turn loop that ends with an answer).

**Test:** The `steps` list from FR2's test has kinds `["ai", "tool", "ai"]`.

### FR4: Agent stops after 4 AI calls
A confused model that keeps asking for tools must not loop forever. After the 4th AI call, the agent stops and returns whatever reply text the model gave (which may be empty if the model only asked for tools).

**Test:** With a fake model that asks for tools 100 times, `agent.answer()` makes at most 4 AI calls and returns `ai_calls == 4`.

## Guardrails (enforced in code)

### G1: Privacy is enforced before any AI call
The guard runs in `handler.handle()` before `agent.answer()` is called. A message that names another employee's staff ID is refused with a refusal step, and `handle()` returns immediately. The AI model never sees the refused message, so no prompt injection can bypass this rule.

**How enforced:** `handler.py` calls `guard.refusal_for()` first. If it returns a refusal dict, `handle()` builds a response with a refusal step and no AI call. The agent is not called.

**Test:** `handler.handle({"text": "Show me E012's claims"}, {"employee_id": "E017"})` returns a response with `refusal` set and `steps == [{"kind": "refusal", ...}]`. The usage shows `ai_calls == 0`.

### G2: Cost is limited by a hard AI call cap
The agent counts how many AI calls it has made. The routing edge checks this count: if `ai_calls >= MAX_AI_CALLS`, the edge routes to END, not to the tool step, even if the model asked for tools. The count is checked in the edge (which only routes), and incremented in the model node (which changes state).

**How enforced:** The state has an `ai_calls` counter. The model node increments it after each call. The routing edge returns END if `ai_calls >= 4`, so the loop cannot continue.

**Test:** With a model that never stops, the agent makes exactly 4 AI calls and returns. The 5th call never happens.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module3b.py`** (locked, already written):
   - Guard refuses messages with other employees' IDs (parametrized: E012, e012, E013)
   - Guard allows messages with no ID or the asker's own ID
   - A refused message makes no AI call and no tool call
   - Agent calls tools then answers (2 AI calls, 1 tool call)
   - Steps are in order: ai, tool, ai
   - Tokens are added up across AI calls
   - Agent stops after 4 AI calls with a looping model
   - Two messages in a row through the chat page's route (each gets its own MCP connection)

2. **Manual tests with `ask.py`**:
   - `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (handbook search works)
   - `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 (expense tool works)
   - `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool steps

3. **Code quality**: `uv run check.py` passes (no syntax errors, imports resolve, the functions are implemented).
