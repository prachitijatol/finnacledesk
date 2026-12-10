"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State passed between nodes in the agent graph."""
    # Core data
    session: ClientSession
    asker_id: str
    conversation: list[types.Content]
    
    # Results
    reply: str
    steps: list[dict]
    tool_calls: list  # tool calls from the last AI response
    tool_results: list[dict]  # all tool results from this message
    
    # Counters
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int


async def model_step(state: AgentState) -> dict:
    """Call the AI model with the conversation and available tools."""
    # Get available tools from MCP server
    tools = await list_tools(state["session"])
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Build the updated state
    new_ai_calls = state["ai_calls"] + 1
    new_steps = state["steps"] + [ai_step(new_ai_calls, result)]
    new_conversation = state["conversation"] + [result["content"]]
    
    return {
        "conversation": new_conversation,
        "reply": result["text"],  # overwrite, so final one wins
        "steps": new_steps,
        "ai_calls": new_ai_calls,
        "tool_calls": result["tool_calls"],
        "input_tokens": state["input_tokens"] + result["usage_metadata"]["input_tokens"],
        "output_tokens": state["output_tokens"] + result["usage_metadata"]["output_tokens"],
        "total_tokens": state["total_tokens"] + result["usage_metadata"]["total_tokens"],
    }


async def tool_step(state: AgentState) -> dict:
    """Call each requested tool and prepare results for the model."""
    calls_and_results = []
    new_steps = list(state["steps"])
    new_tool_results = list(state["tool_results"])
    
    for call in state["tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        new_steps.append(make_tool_step(call.name, result, seconds))
        
        # Only add to tool_results if not an exception (for handler.py citations)
        if not isinstance(result, Exception):
            new_tool_results.append({"name": call.name, "data": result})
        
        calls_and_results.append((call, result))
    
    # Append tool reply to conversation
    new_conversation = state["conversation"] + [tool_reply(calls_and_results)]
    
    return {
        "conversation": new_conversation,
        "steps": new_steps,
        "tool_calls": [],  # clear them, they've been processed
        "tool_results": new_tool_results,
    }


def should_continue(state: AgentState) -> str:
    """Decide whether to continue to tools or end."""
    if state["ai_calls"] < MAX_AI_CALLS and len(state.get("tool_calls", [])) > 0:
        return "tools"
    return END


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
    # Initial state
    initial_state: AgentState = {
        "session": session,
        "asker_id": asker_id,
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "tool_calls": [],
        "tool_results": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Extract and return result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
