"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


# Part 2: State structure
class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list  # list of types.Content
    steps: list  # list of dict (the "What I did" lines)
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list  # list of {"name": str, "data": Any}
    reply: str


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
    
    # Part 3: Model step - calls the AI
    async def model_step_impl(state: AgentState) -> AgentState:
        """Call the AI model with the conversation and tools."""
        # Step 3.2: Get tools list
        tools = await list_tools(session)
        
        # Step 3.3: Call the model
        result = await call_model(state["conversation"], tools)
        
        # Step 3.4: Increment AI calls counter
        state["ai_calls"] += 1
        
        # Step 3.5: Accumulate tokens
        usage = result["usage_metadata"]
        state["input_tokens"] += usage["input_tokens"]
        state["output_tokens"] += usage["output_tokens"]
        state["total_tokens"] += usage["total_tokens"]
        
        # Step 3.6: Append AI step to steps list
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Step 3.7: Append model's Content to conversation
        state["conversation"].append(result["content"])
        
        # Step 3.8: If result has text, update reply
        if result["text"]:
            state["reply"] = result["text"]
        
        # Step 3.9: Return updated state
        return state
    
    # Part 4: Tool step - executes requested tools
    async def tool_step_impl(state: AgentState) -> AgentState:
        """Execute all tools the model requested."""
        # Step 4.2: Get the last message from conversation (model's response with tool calls)
        last_content = state["conversation"][-1]
        
        # Step 4.3: Extract tool_calls from that Content's parts
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        # Step 4.4: Create empty list for storing tool call results
        calls_and_results = []
        
        # Step 4.5: Loop through each tool call
        for call in tool_calls:
            start = time.time()
            try:
                # Call the tool
                result = await call_tool(session, call.name, dict(call.args), asker_id)
                
                # Add to tool_results for citations
                state["tool_results"].append({"name": call.name, "data": result})
                
                # Store for tool reply
                calls_and_results.append((call, result))
                
                # Add tool step to steps list
                seconds = round(time.time() - start, 2)
                state["steps"].append(tool_step(call.name, result, seconds))
                
            except Exception as e:
                # On exception, pass error to model
                calls_and_results.append((call, e))
                seconds = round(time.time() - start, 2)
                state["steps"].append(tool_step(call.name, e, seconds))
        
        # Step 4.6: Create tool reply Content
        tool_reply_content = tool_reply(calls_and_results)
        
        # Step 4.7: Append tool reply Content to conversation
        state["conversation"].append(tool_reply_content)
        
        # Step 4.8: Return updated state
        return state
    
    # Part 5: Routing logic - decides where to go next
    def should_continue(state: AgentState) -> str:
        """Route to tool_step if model requested tools and under limit, else END."""
        # Step 5.2: Get the last message from conversation
        last_content = state["conversation"][-1]
        
        # Step 5.3: Check if any parts have function_call
        has_tool_calls = any(part.function_call for part in last_content.parts)
        
        # Step 5.4: If no tool calls OR at limit, return END
        if not has_tool_calls or state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Step 5.5: Otherwise return "tool_step"
        return "tool_step"
    
    # Part 6: Graph construction
    # Step 6.1: Create initial state with the user's message
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
    }
    
    # Step 6.4: Create StateGraph
    graph = StateGraph(AgentState)
    
    # Step 6.5: Add nodes
    graph.add_node("model_step", model_step_impl)
    graph.add_node("tool_step", tool_step_impl)
    
    # Step 6.6: Set entry point
    graph.set_entry_point("model_step")
    
    # Step 6.7: Add conditional edge from model_step
    graph.add_conditional_edges("model_step", should_continue)
    
    # Step 6.8: Add edge from tool back to model
    graph.add_edge("tool_step", "model_step")
    
    # Step 6.9: Compile the graph
    app = graph.compile()
    
    # Step 6.10: Invoke the graph
    final_state = await app.ainvoke(initial_state)
    
    # Step 6.11: Return dict with required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
