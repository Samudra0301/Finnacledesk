"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import Any, TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the LangGraph agent."""
    conversation: list  # list of types.Content objects
    steps: list  # list of step dicts for the "What I did" display
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list  # list of {"name": tool_name, "data": result}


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
    
    # Create closures for the step functions that have session and asker_id in scope
    async def model_node(state: AgentState) -> AgentState:
        """Call the AI model and update the state."""
        tools = await list_tools(session)
        result = await call_model(state["conversation"], tools)
        
        # Update counters and tokens
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Add the AI step to the steps list
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Append the model's Content to the conversation
        state["conversation"].append(result["content"])
        
        return state
    
    async def tool_node(state: AgentState) -> AgentState:
        """Call the requested tools and update the state."""
        # Get the last message (the model's reply with tool calls)
        last_message = state["conversation"][-1]
        
        # Extract tool calls from the message
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        # Call each tool and collect results
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, dict(call.args), asker_id)
                seconds = round(time.time() - start, 2)
                calls_and_results.append((call, result))
                state["tool_results"].append({"name": call.name, "data": result})
                state["steps"].append(tool_step(call.name, result, seconds))
            except Exception as e:
                seconds = round(time.time() - start, 2)
                calls_and_results.append((call, e))
                state["tool_results"].append({"name": call.name, "data": e})
                state["steps"].append(tool_step(call.name, e, seconds))
        
        # Create the tool reply message
        tool_reply_message = tool_reply(calls_and_results)
        state["conversation"].append(tool_reply_message)
        
        return state
    
    def route_after_model(state: AgentState) -> str:
        """Decide where to go after the model step."""
        # Stop if we've hit the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Get the last message
        last_message = state["conversation"][-1]
        
        # Check if it has tool calls
        has_tool_calls = any(part.function_call for part in last_message.parts if part.function_call)
        
        if has_tool_calls:
            return "tool_node"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model_node", model_node)
    graph.add_node("tool_node", tool_node)
    graph.add_edge(START, "model_node")
    graph.add_conditional_edges("model_node", route_after_model)
    graph.add_edge("tool_node", "model_node")
    
    app = graph.compile()
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Extract the reply: get the text from the last model message
    reply = ""
    for message in reversed(final_state["conversation"]):
        if message.role == "model":
            # Get text from parts, excluding thoughts
            reply = "".join(part.text for part in message.parts if part.text and not part.thought).strip()
            break
    
    # Return the result
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
