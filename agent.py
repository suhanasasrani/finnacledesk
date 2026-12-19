"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Define the nodes as inner functions so they can access session and asker_id
    async def model_node(state):
        """Call the AI model with the conversation so far."""
        tools = await list_tools(session)
        result = await call_model(state["conversation"], tools)
        
        # Update state with the model's response
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Append the step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Append the model's Content to the conversation
        state["conversation"].append(result["content"])
        
        # Update reply if the model gave text
        if result["text"]:
            state["reply"] = result["text"]
        
        return state
    
    async def tool_node(state):
        """Call the tools the model requested."""
        # Get the last message (the model's reply with tool calls)
        last_message = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                elapsed = time.time() - start
                state["tool_results"].append({"name": call.name, "data": result})
                state["steps"].append(tool_step(call.name, result, elapsed))
                calls_and_results.append((call, result))
            except Exception as error:
                elapsed = time.time() - start
                state["tool_results"].append({"name": call.name, "data": error})
                state["steps"].append(tool_step(call.name, error, elapsed))
                calls_and_results.append((call, error))
        
        # Build the tool reply message and append to conversation
        state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    def route_after_model(state):
        """Route to tools if the model asked for them and we haven't hit the limit."""
        last_message = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_message.parts if hasattr(part, "function_call"))
        
        if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
            return "tools"
        return END
    
    # Build the graph
    graph = StateGraph(dict)
    graph.add_node("model", model_node)
    graph.add_node("tools", tool_node)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
    }
    
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
