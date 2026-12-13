"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from operator import add
from typing import Annotated, Any, TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as format_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state, accumulated across steps."""
    conversation: Annotated[list[types.Content], add]
    steps: Annotated[list[dict], add]
    ai_calls: Annotated[int, add]
    input_tokens: Annotated[int, add]
    output_tokens: Annotated[int, add]
    total_tokens: Annotated[int, add]
    tool_results: Annotated[list[dict], add]
    session: Any  # MCP ClientSession, passed through
    asker_id: str  # passed through


async def model_step(state: State) -> dict:
    """Call the AI model. It decides whether to answer or ask for tools."""
    tools = await list_tools(state["session"])
    result = await call_model(state["conversation"], tools)
    
    return {
        "conversation": [result["content"]],
        "steps": [ai_step(state["ai_calls"] + 1, result)],
        "ai_calls": 1,
        "input_tokens": result["usage_metadata"]["input_tokens"],
        "output_tokens": result["usage_metadata"]["output_tokens"],
        "total_tokens": result["usage_metadata"]["total_tokens"],
    }


async def tool_step(state: State) -> dict:
    """Call the tools the model requested, then give the results back to the model."""
    last_message = state["conversation"][-1]
    tool_calls = [p.function_call for p in last_message.parts if p.function_call]
    
    calls_and_results = []
    steps_to_add = []
    tool_results_to_add = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
        except Exception as e:
            result = e
        seconds = time.time() - start
        
        calls_and_results.append((call, result))
        steps_to_add.append(format_tool_step(call.name, result, seconds))
        tool_results_to_add.append({"name": call.name, "data": result})
    
    reply_message = tool_reply(calls_and_results)
    
    return {
        "conversation": [reply_message],
        "steps": steps_to_add,
        "tool_results": tool_results_to_add,
    }


def route_after_model(state: State) -> str:
    """Decide where to go after the model step: to tools, or end."""
    last_message = state["conversation"][-1]
    has_tool_calls = any(p.function_call for p in last_message.parts if p.function_call)
    
    if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    return END


# Build the graph
graph = StateGraph(State)
graph.add_node("model", model_step)
graph.add_node("tools", tool_step)
graph.set_entry_point("model")
graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
graph.add_edge("tools", "model")
app = graph.compile()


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
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    final_state = await app.ainvoke(initial_state)
    
    # Extract the reply: get the last message's text if it's from the model and has no tool calls
    last_message = final_state["conversation"][-1]
    reply = ""
    if last_message.role == "model":
        has_tool_calls = any(p.function_call for p in last_message.parts if p.function_call)
        if not has_tool_calls:
            reply = "".join(p.text for p in last_message.parts if p.text).strip()
    
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
