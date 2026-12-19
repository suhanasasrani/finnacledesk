# Module 3b Execution Plan

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the text (pattern: `\bE\d{3}\b`, case-insensitive)
- If any found ID is not the asker's ID (compare case-insensitively), return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

The title and reason should be plain words an employee can understand, explaining that questions about other employees' data are not allowed.

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Build a LangGraph `StateGraph` with:
  - **State**: a dict with `conversation` (list of Content objects), `steps` (list), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens` (ints), `tool_results` (list), and `reply` (str)
  - **model_node**: an async function that calls `list_tools()` and `call_model()`, increments `ai_calls`, adds token counts, appends an `ai_step()`, updates `reply` if the model gave text, and returns the updated state
  - **tool_node**: an async function that calls each tool the model requested with `call_tool()`, appends a `tool_step()` for each, appends to `tool_results`, and builds the tool reply message with `tool_reply()`, returning the updated state
  - **route_after_model**: a function (not async) that returns `"tools"` if the model asked for tools AND `ai_calls < MAX_AI_CALLS`, otherwise returns `END`
- Wire the graph: `START -> model_node`, `model_node -> route_after_model`, `route_after_model -> tool_node` (conditional), `tool_node -> model_node`
- Compile and run the graph with the initial state (conversation starts with the user's message)
- Return the final state with the fields the docstring lists

## Tests to Write
No new test files. The locked test file `tests/test_module3b.py` already has all the tests:
- Guard tests (refuses other IDs, allows own ID or no ID)
- Agent tests (calls tools then answers, steps in order, tokens added, stops after 4 calls)
- Integration test (two messages through the chat route)

I will run `uv run pytest tests/test_module3b.py` after writing the code.

## What I Will Not Do
- **Conversation memory**: not in this module (the full build has it)
- **Ask questions back to the user**: not in this module
- **Allow-list of approved questions**: not in this module
- **Change the given files**: `mcp_runtime.py`, `model_tools.py`, `handler.py`, and the test file stay as they are
- **Add extra abstractions**: the agent is one function with a small graph, no extra classes or helpers

## Order of Work
1. Implement `guard.refusal_for()` in `guard.py`
2. Implement `agent.answer()` in `agent.py`
3. Run the tests and manual checks from the success criteria
4. Run `uv run check.py`
