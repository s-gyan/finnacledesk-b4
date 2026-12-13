# Code Generation Plan - Module 3b

## Part 1: Guard Implementation (`guard.py`)

- [x] **Step 1.1:** Import `re` module for regex pattern matching
- [x] **Step 1.2:** Define regex pattern `STAFF_ID_PATTERN = r'\b[Ee]\d{3}\b'` to match staff IDs like E012 or e012 with word boundaries
- [x] **Step 1.3:** In `refusal_for()`, use `re.findall()` to extract all staff IDs from the text
- [x] **Step 1.4:** Normalize the asker_id to uppercase for comparison
- [x] **Step 1.5:** Loop through found IDs and check if any (uppercased) differs from the asker's ID
- [x] **Step 1.6:** If a different ID is found, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}` (or similar clear message)
- [x] **Step 1.7:** If no different IDs found, return `None`

## Part 2: Agent State Structure (`agent.py`)

- [x] **Step 2.1:** Import required modules: `from typing import TypedDict`, `from langgraph.graph import StateGraph, END`
- [x] **Step 2.2:** Import from model_tools: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] **Step 2.3:** Import `types` from `google.genai` for Content objects
- [x] **Step 2.4:** Define `AgentState` TypedDict with fields:
  - `conversation`: list (of types.Content)
  - `steps`: list (of dict)
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list (of dict)
  - `reply`: str

## Part 3: Agent Model Step (`agent.py`)

- [x] **Step 3.1:** Define async function `model_step(state: AgentState) -> AgentState`
- [x] **Step 3.2:** Get tools list using `await list_tools(session)` (session needs to be accessible - will pass via closure or state)
- [x] **Step 3.3:** Call the model: `result = await call_model(state["conversation"], tools)`
- [x] **Step 3.4:** Increment `state["ai_calls"] += 1`
- [x] **Step 3.5:** Accumulate tokens: add result's usage_metadata to state's token fields
- [x] **Step 3.6:** Append AI step to steps list: `state["steps"].append(ai_step(state["ai_calls"], result))`
- [x] **Step 3.7:** Append model's Content to conversation: `state["conversation"].append(result["content"])`
- [x] **Step 3.8:** If result has text, update `state["reply"] = result["text"]`
- [x] **Step 3.9:** Return the updated state

## Part 4: Agent Tool Step (`agent.py`)

- [x] **Step 4.1:** Define async function `tool_step(state: AgentState) -> AgentState`
- [x] **Step 4.2:** Get the last message from conversation (the model's response with tool calls)
- [x] **Step 4.3:** Extract tool_calls from that Content's parts
- [x] **Step 4.4:** Create empty list `calls_and_results = []` for storing tool call results
- [x] **Step 4.5:** Loop through each tool call:
  - Wrap in try/except
  - Call `result = await call_tool(session, call.name, dict(call.args), asker_id)` 
  - Add `{"name": call.name, "data": result}` to `state["tool_results"]`
  - Append `(call, result)` to `calls_and_results`
  - On exception, append `(call, exception)` instead
  - Add tool step to steps list using `tool_step(call.name, result, seconds=0.0)` (time tracking simplified)
- [x] **Step 4.6:** Create tool reply Content using `tool_reply(calls_and_results)`
- [x] **Step 4.7:** Append tool reply Content to conversation
- [x] **Step 4.8:** Return the updated state

## Part 5: Agent Routing Logic (`agent.py`)

- [x] **Step 5.1:** Define function `should_continue(state: AgentState) -> str`
- [x] **Step 5.2:** Get the last message from conversation (the model's latest response)
- [x] **Step 5.3:** Check if any parts have function_call
- [x] **Step 5.4:** If no tool calls OR `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] **Step 5.5:** Otherwise return `"tool_step"` (the node name)

## Part 6: Agent Graph Construction (`agent.py`)

- [x] **Step 6.1:** In `answer()`, create initial state with the user's message: `conversation = [types.Content(role="user", parts=[types.Part(text=text)])]`
- [x] **Step 6.2:** Initialize state dict with all fields (conversation, empty steps, 0 counts, empty tool_results, empty reply)
- [x] **Step 6.3:** Create closure functions for model_step and tool_step that capture `session` and `asker_id`
- [x] **Step 6.4:** Create `graph = StateGraph(AgentState)`
- [x] **Step 6.5:** Add nodes: `graph.add_node("model_step", model_step_closure)` and `graph.add_node("tool_step", tool_step_closure)`
- [x] **Step 6.6:** Set entry point: `graph.set_entry_point("model_step")`
- [x] **Step 6.7:** Add conditional edge: `graph.add_conditional_edges("model_step", should_continue)`
- [x] **Step 6.8:** Add edge from tool back to model: `graph.add_edge("tool_step", "model_step")`
- [x] **Step 6.9:** Compile the graph: `app = graph.compile()`
- [x] **Step 6.10:** Invoke the graph: `final_state = await app.ainvoke(initial_state)`
- [x] **Step 6.11:** Return dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results from final_state

## Part 7: Testing

- [x] **Step 7.1:** Run unit tests: `uv run pytest tests/test_module3b.py -v`
- [x] **Step 7.2:** Verify all 8 tests pass
- [x] **Step 7.3:** Run integration test 1: `uv run ask.py "What is my meal limit?" --as E012` - check for FIN-001
- [x] **Step 7.4:** Run integration test 2: `uv run ask.py "What is the status of my last claim?" --as E017` - check for EXP-0033
- [x] **Step 7.5:** Run integration test 3: `uv run ask.py "Show me E012's claims" --as E017` - check refused with no AI/tool steps
- [x] **Step 7.6:** Run quality check: `uv run check.py` - verify all PASS
- [x] **Step 7.7:** Fix any issues found
- [x] **Step 7.8:** Re-run all tests after fixes
