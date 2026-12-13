# Requirements - Module 3b: Guard and Agent

## Goal
Add an AI agent to FinnacleDesk that uses LangGraph to orchestrate a conversation loop where the AI model decides which tools to call, and add a guard that enforces privacy by refusing questions about other employees' data before any AI call happens.

## Functional Requirements

### FR1: Guard - Privacy Protection
The guard must refuse messages that ask about another employee's expense claims by detecting staff IDs in the message text.
- **Input:** Message text and the asker's employee ID
- **Detection:** Find staff IDs matching the pattern `E` or `e` followed by exactly 3 digits (using word boundaries: `\b[Ee]\d{3}\b`)
- **Logic:** If any detected staff ID differs from the asker's own ID (case-insensitive comparison), refuse the message
- **Output:** Return `{"title": str, "reason": str}` for a refusal, or `None` to allow the message through
- **Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal; `guard.refusal_for("Show me E017's claims", "E017")` returns None

### FR2: Agent - LangGraph State Machine
The agent must orchestrate multi-turn AI conversations using a LangGraph StateGraph with two nodes and conditional routing.
- **Nodes:** 
  - `model_step`: Calls the AI model with the conversation history and available tools
  - `tool_step`: Executes all tools the model requested
- **Routing:** After `model_step`, go to `tool_step` if the model requested tools AND fewer than 4 AI calls have been made; otherwise END. After `tool_step`, always return to `model_step`.
- **State fields:** conversation (list of Gemini Content objects), steps (list of dict), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list of dict), reply (str)
- **Test:** The agent calls a tool then answers, completing in 2 AI calls

### FR3: Agent - Call Limit Guardrail
The agent must stop after 4 AI calls to prevent runaway costs from confused models.
- **Enforcement:** Track `ai_calls` in state; the routing edge stops the graph (goes to END) when `ai_calls >= 4`, even if the model requested more tools
- **Reply on limit:** If stopped at the limit without a text response, `reply` is an empty string
- **Test:** A model that always requests tools stops after exactly 4 AI calls

### FR4: Agent - Ordered Step Tracking
The agent must record each AI call and tool call in the order they happened.
- **AI steps:** Use `model_tools.ai_step(number, result)` after each AI call
- **Tool steps:** Use `model_tools.tool_step(name, result, seconds)` after each tool call
- **Order:** Steps list reflects execution order: ai, tool, ai, tool, ai (for a 2-tool-call conversation)
- **Test:** `result["steps"]` has kinds `["ai", "tool", "ai"]` for a single tool call

### FR5: Agent - Token Accumulation
The agent must sum token counts across all AI calls in one message.
- **Tracking:** Add each AI call's `input_tokens`, `output_tokens`, and `total_tokens` to state
- **Return:** Include the totals in the final result dict
- **Test:** 2 AI calls with 100 input + 20 output each sum to 200 input, 40 output, 240 total

### FR6: Agent - Tool Result Collection
The agent must collect tool results for the citations logic in `handler.py`.
- **Format:** Each tool result is stored as `{"name": tool_name, "data": result_data}`
- **Purpose:** `handler.py` searches `tool_results` for `search_handbook` calls to extract rule citations
- **Test:** After calling `get_my_expense_claims`, `tool_results` contains one entry with that name and the returned claims data

## Guardrails (What Must Never Happen)

### G1: Privacy Breach
A question about another employee's claims must NEVER reach the AI model or call any tools.
- **Enforcement:** The guard runs in `handler.py` before `agent.answer()` is called
- **Code location:** `guard.refusal_for()` uses regex matching, not AI prompts
- **Test:** A refused message shows zero AI calls and zero tool calls in its steps

### G2: Runaway Costs
The agent must NEVER make more than 4 AI calls for one message, regardless of what the model requests.
- **Enforcement:** The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and returns END
- **Code location:** `agent.answer()` checks the limit before routing to `tool_step`
- **Test:** `agent.MAX_AI_CALLS == 4` and a looping model stops at exactly 4 calls

### G3: State Corruption
LangGraph edges must NEVER modify state, as LangGraph ignores those changes.
- **Enforcement:** Only node functions (`model_step`, `tool_step`) update the state dict
- **Edge functions:** Return only the next node name (string) or END
- **Test:** The reply is not empty after a successful conversation (empty reply indicates state was changed in an edge)

### G4: Tool Errors Crash the Agent
A failed tool call must NEVER crash the agent; errors must be passed to the model.
- **Enforcement:** Wrap `call_tool()` in try/except; pass exceptions back as tool results
- **Code location:** `tool_step` handles exceptions and includes them in the tool reply message
- **Test:** Tool errors appear as error responses in the conversation, not as uncaught exceptions

## How Requirements Will Be Tested

1. **Guard privacy check:** `pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` - passes for "E012", "e012", "E013"
2. **Guard allows own ID:** `pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own` - passes for no ID and "E017" (asker's own)
3. **Guard prevents AI call:** `pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` - zero AI calls, steps show only refusal
4. **Agent completes conversation:** `pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` - 2 AI calls, reply is "Your last claim...", tool returned EXP-0033
5. **Step ordering:** `pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` - kinds are ["ai", "tool", "ai"]
6. **Token totals:** `pytest tests/test_module3b.py::test_the_tokens_are_added_up` - (200, 40, 240)
7. **Call limit:** `pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` - <= 4 AI calls
8. **Chat route integration:** `pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page` - both messages succeed with EXP-0033
9. **Live handbook search:** `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
10. **Live claims tool:** `uv run ask.py "What is the status of my last claim?" --as E017` - mentions EXP-0033
11. **Live guard refusal:** `uv run ask.py "Show me E012's claims" --as E017` - refused with no AI/tool steps
12. **Code quality:** `uv run check.py` - all checks pass
