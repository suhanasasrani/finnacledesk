# Module 3b: Requirement Verification Questions

## Question 1: Staff ID pattern matching
When checking if a message names another employee's staff ID, should the guard match only the exact pattern (letter E followed by exactly 3 digits), or should it also catch variations like "E12" (2 digits) or "E0012" (4 digits)?

A. Match only E followed by exactly 3 digits (E012, e012) ✓ **Recommended**  
B. Match E followed by 2 to 4 digits  
C. Match any E followed by digits  
D. Other (please describe)

**Why recommended:** The employee data shows staff IDs follow the E### pattern (3 digits). Matching only this pattern avoids false positives from other text like "E5" or "E10000".

[Answer]: 
A


## Question 2: What if a message mentions multiple staff IDs?
If a message says "Compare E012's claims with E015's claims" (two other employees), should we:

A. Refuse if any staff ID other than the asker's appears ✓ **Recommended**  
B. Refuse only if all staff IDs are not the asker's  
C. Allow it if the asker's ID is also mentioned  
D. Other (please describe)

**Why recommended:** The guardrail is about privacy: if the message asks about any other employee's data, refuse it. This is the clearest and safest rule.

[Answer]: 

A

## Question 3: Agent loop termination
When the agent reaches 4 AI calls, should it:

A. Stop immediately and return whatever reply text the model gave so far (may be empty) ✓ **Recommended**  
B. Stop and return a custom "limit reached" message  
C. Make one final AI call to get a proper answer  
D. Other (please describe)

**Why recommended:** The test `test_the_agent_stops_after_four_ai_calls` expects `ai_calls <= 4` and doesn't check for a specific message. Returning the model's last text (even if empty) is simplest and matches the requirement "stops after 4 AI calls".

[Answer]: 

A

## Question 4: State structure for the agent
What should the state dict passed between LangGraph nodes contain?

A. `conversation` (list of Content objects), `steps` (list), counters for tokens and AI calls, `tool_results`, and `reply` ✓ **Recommended**  
B. Only `conversation` and `reply`  
C. A custom TypedDict class defining all fields  
D. Other (please describe)

**Why recommended:** The agent needs to track the conversation for the model, accumulate steps for the return value, count AI calls for the 4-call limit, gather tool results for citations, and store the final reply text. This structure supports all requirements.

[Answer]: 

A

## Question 5: Routing after a model call
After a model call, the edge should route to:

A. Tool step if the model asked for tools AND fewer than MAX_AI_CALLS have been made; otherwise END ✓ **Recommended**  
B. Tool step if the model asked for tools (no call limit check in the edge)  
C. Always to the tool step, which decides whether to call tools  
D. Other (please describe)

**Why recommended:** The edge checks both conditions: tools were requested and we haven't hit the limit. This prevents the loop from exceeding 4 AI calls. The edge only routes; it doesn't change state.

[Answer]: 

A

## Question 6: When to add steps to the state
When should `ai_step()` and `tool_step()` results be appended to `state["steps"]`?

A. Inside the model_node and tool_node respectively, after the work is done ✓ **Recommended**  
B. In the routing edge, after checking what happened  
C. At the end, after the graph finishes  
D. Other (please describe)

**Why recommended:** The rule says "change state only inside the steps (nodes)". The edge ignores state changes. Each node appends its own step as it completes the work, so the steps are in the order they happened.

[Answer]: 

A

## Assumptions
1. Staff IDs in messages can be case-insensitive (E012 or e012 both match).
2. The guard should use a regex to find staff ID patterns in the text.
3. The agent's model step and tool step are async functions because they call async helpers (`call_model`, `call_tool`).
4. The final return from `agent.answer()` includes `reply`, `steps`, `ai_calls`, token counts, and `tool_results` as shown in the docstring.
5. LangGraph 1.2.16 uses `StateGraph`, `START`, and `END` as the graph-building API.
