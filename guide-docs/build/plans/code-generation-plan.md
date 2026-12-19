# Module 3b Code Generation Plan

## Step 1: Implement `guard.refusal_for()` in `guard.py`
- [x] Import `re` module at the top of the file
- [x] Define the staff ID regex pattern: `\bE\d{3}\b` with case-insensitive flag
- [x] Find all staff IDs in the message text using `re.findall()`
- [x] Normalize both the found IDs and the asker_id to uppercase for comparison
- [x] If any found ID doesn't match the asker's ID, return a refusal dict with:
  - `title`: "Access to other employees' data not permitted"
  - `reason`: "You can only view your own expense claims and data."
- [x] If no other employee IDs are found, return `None`

## Step 2: Import required modules in `agent.py`
- [x] Import `time` for timing tool calls
- [x] Import `END, START, StateGraph` from `langgraph.graph`
- [x] Import `types` from `google.genai` (for Content objects)
- [x] Import the helpers from `model_tools`: `ai_step, call_model, call_tool, list_tools, tool_reply, tool_step`

## Step 3: Define the state structure and nodes
- [x] Define `MAX_AI_CALLS = 4` constant (already exists in the file)
- [x] Create the initial state dict with all required fields: `conversation`, `steps`, `ai_calls`, token counts, `tool_results`, `reply`
- [x] Define `model_node(state)` as an async function that:
  - Gets the tools list with `await list_tools(session)`
  - Calls the model with `await call_model(state["conversation"], tools)`
  - Increments `state["ai_calls"]`
  - Adds the usage tokens to the running totals
  - Appends `ai_step(state["ai_calls"], result)` to `state["steps"]`
  - Appends the model's Content to `state["conversation"]`
  - Updates `state["reply"]` with the model's text if it's not empty
  - Returns the updated state

## Step 4: Define the tool node
- [x] Define `tool_node(state)` as an async function that:
  - Gets the last message from the conversation (the model's reply with tool calls)
  - For each tool call in that message:
    - Records the start time
    - Calls `await call_tool(session, call.name, call.args, asker_id)`
    - Records the elapsed time
    - Appends to `state["tool_results"]`: `{"name": call.name, "data": result or error}`
    - Appends `tool_step(call.name, result or error, elapsed)` to `state["steps"]`
  - Builds the tool reply message with `tool_reply(calls_and_results)`
  - Appends that message to `state["conversation"]`
  - Returns the updated state

## Step 5: Define the routing edge
- [x] Define `route_after_model(state)` as a regular (not async) function that:
  - Gets the last message from the conversation
  - Checks if it has tool calls
  - Checks if `state["ai_calls"] < MAX_AI_CALLS`
  - If both conditions are true, returns `"tools"` (the name of the tool node)
  - Otherwise returns `END`

## Step 6: Build and run the graph
- [x] Create a `StateGraph` (note: in langgraph 1.2.16, use dict-based state, not TypedDict)
- [x] Add the two nodes: `.add_node("model", model_node)` and `.add_node("tools", tool_node)`
- [x] Add edges: `START` to `"model"`, `"model"` to `route_after_model` (conditional), `"tools"` to `"model"`
- [x] Compile the graph with `.compile()`
- [x] Run the graph with `.invoke(initial_state)` (the invoke method is async, so use `await`)
- [x] Extract and return the final state fields: `reply`, `steps`, `ai_calls`, token counts, `tool_results`

## Step 7: Handle the session and asker_id in closures
- [x] Since `model_node` and `tool_node` need access to `session` and `asker_id`, but LangGraph nodes only receive `state`, define them as inner functions inside `answer()` where they can access the outer scope
- [x] The routing function only needs state, so it can also be an inner function

## Step 8: Test the implementation
- [x] Run `uv run pytest tests/test_module3b.py` and verify all tests pass
- [x] Run the manual checks from success_criteria
- [x] Run `uv run check.py`
