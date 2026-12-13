# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py` - Add staff ID detection and refusal logic
**Change:** Implement `refusal_for(text, asker_id)` function
**What it does:**
- Use regex `\b[Ee]\d{3}\b` to find all staff IDs in the message text
- Compare each found ID to the asker's ID (case-insensitive)
- Return `{"title": "...", "reason": "..."}` if any other employee's ID is found
- Return `None` if no IDs found or only the asker's own ID

**Why first:** The guard must work independently before we build the agent

### 2. `agent.py` - Implement LangGraph agent
**Change:** Implement `answer(session, text, asker_id)` function
**What it does:**
- Create a TypedDict for state with fields: conversation, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results, reply
- Build a StateGraph with two nodes:
  - `model_step`: Lists tools, calls the model, updates tokens and steps, appends model's Content to conversation
  - `tool_step`: Calls each requested tool (catching exceptions), creates tool reply Content, updates steps
- Add conditional edge from `model_step`: route to `tool_step` if model requested tools AND ai_calls < 4, else END
- Add edge from `tool_step` back to `model_step`
- Set `model_step` as entry point
- Compile and invoke the graph
- Return dict with reply, steps, ai_calls, tokens, and tool_results

**Why second:** Builds on the established guard pattern

## Tests to Run

### Unit Tests (Locked - in `tests/test_module3b.py`)
1. `test_the_guard_refuses_another_employees_id` - Guard catches E012, e012, E013
2. `test_the_guard_lets_through_no_id_or_the_askers_own` - Guard allows own ID or no ID
3. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` - Refusal prevents AI
4. `test_the_agent_calls_the_tool_then_answers` - Basic agent flow works
5. `test_the_steps_are_in_the_order_they_happened` - Step order is correct
6. `test_the_tokens_are_added_up` - Token accumulation works
7. `test_the_agent_stops_after_four_ai_calls` - Call limit enforced
8. `test_two_messages_in_a_row_through_the_chat_page` - Multiple messages work

### Integration Tests (via `ask.py`)
9. Handbook search: `uv run ask.py "What is my meal limit?" --as E012` → cites FIN-001
10. Claims tool: `uv run ask.py "What is the status of my last claim?" --as E017` → mentions EXP-0033
11. Guard refusal: `uv run ask.py "Show me E012's claims" --as E017` → refused, no AI/tool steps

### Code Quality
12. `uv run check.py` - All quality checks pass

## What Will NOT Be Done

The following are mentioned in the full FinnacleDesk build but are explicitly excluded from this module:

1. **Conversation memory** - No session history across multiple messages
2. **Clarifying questions** - Agent does not ask follow-up questions to the user
3. **YAML allow-list** - No configuration file for allowed employee ID access patterns
4. **Custom test file** - No additional tests beyond the locked test file (unless debugging requires it)
5. **Error messages to users** - Using default error handling from `handler.py`
6. **Optimization** - No caching, no parallel tool calls, basic implementation only

## Order of Work

1. Implement `guard.refusal_for()` in `guard.py`
2. Test the guard with its three test functions
3. Implement `agent.answer()` in `agent.py`
4. Test the agent with all eight test functions
5. Run live integration tests via `ask.py`
6. Run `check.py` for code quality
7. Fix any issues found
8. Document completion in audit trail
