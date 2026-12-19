"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply
from model_tools import tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The state that flows through the agent graph."""
    conversation: list  # Content objects from Gemini
    ai_call_count: int  # number of AI calls made so far
    steps: list  # "What I did" step descriptions
    tool_results: list  # tool data to return: [{"name": ..., "data": ...}]
    reply: str  # final text reply to user
    prompt_tokens: int  # total input tokens
    completion_tokens: int  # total output tokens
    session: ClientSession  # MCP session (passed through)
    asker_id: str  # who is asking (passed through)


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the current conversation and available tools."""
    session = state["session"]
    tools = await list_tools(session)
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Update state - increment AI call count
    state["ai_call_count"] += 1
    
    # Add tokens
    state["prompt_tokens"] += result["usage_metadata"]["input_tokens"]
    state["completion_tokens"] += result["usage_metadata"]["output_tokens"]
    
    # Record this AI step
    state["steps"].append(ai_step(state["ai_call_count"], result))
    
    # Append the model's content to conversation
    state["conversation"].append(result["content"])
    
    # If the model gave a text reply, save it
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Execute the tools the model requested."""
    # Get the last message (model's response with tool calls)
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    session = state["session"]
    asker_id = state["asker_id"]
    
    # Execute each tool call
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, dict(call.args), asker_id)
            calls_and_results.append((call, result))
            state["tool_results"].append({"name": call.name, "data": result})
            state["steps"].append(make_tool_step(call.name, result, time.time() - start))
        except Exception as error:
            calls_and_results.append((call, error))
            state["steps"].append(make_tool_step(call.name, error, time.time() - start))
    
    # Create tool reply message for Gemini
    tool_reply_content = tool_reply(calls_and_results)
    state["conversation"].append(tool_reply_content)
    
    return state


def routing_edge(state: AgentState) -> str:
    """Decide where to go after the model step: tools or end."""
    # Check if we've hit the limit
    if state["ai_call_count"] >= MAX_AI_CALLS:
        return END
    
    # Check if the model requested tools
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts)
    
    if has_tool_calls:
        return "tools"
    else:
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
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    
    # Add edges
    graph.add_conditional_edges("model", routing_edge)
    graph.add_edge("tools", "model")
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Compile
    compiled = graph.compile()
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_call_count": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "session": session,
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
    # Build response
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_call_count"],
        "input_tokens": final_state["prompt_tokens"],
        "output_tokens": final_state["completion_tokens"],
        "total_tokens": final_state["prompt_tokens"] + final_state["completion_tokens"],
        "tool_results": final_state["tool_results"],
    }
