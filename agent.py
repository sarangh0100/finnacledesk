"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from operator import add
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State schema for the agent graph."""
    contents: Annotated[list, add]  # Gemini conversation
    tools: list  # MCP tool schemas
    steps: Annotated[list, add]  # What happened
    ai_calls: Annotated[int, add]  # Count of AI calls
    input_tokens: Annotated[int, add]
    output_tokens: Annotated[int, add]
    total_tokens: Annotated[int, add]
    tool_results: Annotated[list, add]  # For citations
    reply: str  # Final answer
    # Note: session and asker_id are passed via closures, not state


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
    
    # Model step: call the AI model
    async def model_step(state: AgentState) -> dict:
        result = await call_model(state["contents"], state["tools"])
        
        # Increment AI call count
        new_ai_calls = 1
        
        # Add step
        new_steps = [ai_step(state["ai_calls"] + new_ai_calls, result)]
        
        # Add tokens
        usage = result["usage_metadata"]
        new_input = usage["input_tokens"]
        new_output = usage["output_tokens"]
        new_total = usage["total_tokens"]
        
        # Set reply if model answered (no tool calls)
        new_reply = result["text"] if not result["tool_calls"] else state["reply"]
        
        return {
            "contents": [result["content"]],
            "ai_calls": new_ai_calls,
            "steps": new_steps,
            "input_tokens": new_input,
            "output_tokens": new_output,
            "total_tokens": new_total,
            "reply": new_reply,
        }
    
    # Tool step: call the tools the model requested
    async def tool_step_node(state: AgentState) -> dict:
        # Get the last content (the model's most recent response)
        last_content = state["contents"][-1]
        
        # Extract tool calls from the last content
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        calls_and_results = []
        new_steps = []
        new_tool_results = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, dict(call.args), asker_id)
                seconds = round(time.time() - start, 2)
                calls_and_results.append((call, result))
                new_steps.append(tool_step(call.name, result, seconds))
                new_tool_results.append({"name": call.name, "data": result})
            except Exception as e:
                seconds = round(time.time() - start, 2)
                calls_and_results.append((call, e))
                new_steps.append(tool_step(call.name, e, seconds))
                new_tool_results.append({"name": call.name, "data": None})
        
        # Create tool reply message
        tool_message = tool_reply(calls_and_results)
        
        return {
            "contents": [tool_message],
            "steps": new_steps,
            "tool_results": new_tool_results,
        }
    
    # Routing function: decide where to go after the model step
    def route_after_model(state: AgentState) -> str:
        # Stop if we've reached the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Get the last content
        last_content = state["contents"][-1]
        
        # Check if it has tool calls
        has_tool_calls = any(part.function_call for part in last_content.parts if hasattr(part, 'function_call'))
        
        if has_tool_calls:
            return "tools"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    app = graph.compile()
    
    # Initialize state
    tools = await list_tools(session)
    user_message = types.Content(role="user", parts=[types.Part(text=text)])
    
    initial_state: AgentState = {
        "contents": [user_message],
        "tools": tools,
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
    }
    
    # Invoke the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the fields handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
