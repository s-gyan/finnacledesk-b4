# Module 3b Audit Trail

## Start, 2026-12-13T12:14:15Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the given files (`handler.py`, `model_tools.py`, `mcp_runtime.py`, `guard.py`, `agent.py`) and the locked test file. Examined the previous module's history to understand the existing structure. Created the `guide-docs` folder structure and initialized the audit trail.
**Decision:** Starting Module 3b with the G.U.I.D.E. workflow. Next step is Requirements (Discover).


## Requirements, 2026-12-13T12:24:09Z
**Student said:** "I have answered all questions. proceed"
**Done:** Read the student's answers to all 6 verification questions (all matched recommendations: C, A, A, A, A, A). Wrote the requirements document covering 6 functional requirements (FR1-FR6) and 4 guardrails (G1-G4), with 12 specific test criteria. The document is about 320 words in the core requirements section, meeting the guideline for a module with one deliverable.
**Decision:** Requirements complete and ready for approval.


## Requirements Approval, 2026-12-13T12:30:04Z
**Student said:** "I have reviewed it. pls proceed"
**Done:** Requirements approved.
**Decision:** Moving to Execution Plan stage.


## Execution Plan, 2026-12-13T12:30:04Z
**Student said:** (continuing from approval)
**Done:** Wrote execution plan covering 2 files to change (guard.py, agent.py), 12 tests to run (8 unit + 3 integration + 1 quality check), and 6 things explicitly not being built. Plan explains why guard comes first (independent) and agent second (builds on guard pattern). Order of work goes from guard implementation through testing to documentation.
**Decision:** Execution plan complete and ready for approval.


## Execution Plan Approval, 2026-12-13T12:35:27Z
**Student said:** "proceed"
**Done:** Execution plan approved.
**Decision:** Moving to Code Generation Plan stage.


## Code Generation Plan, 2026-12-13T12:35:27Z
**Student said:** (continuing from approval)
**Done:** Wrote code generation plan with 46 checkboxes across 7 parts: guard implementation (7 steps), agent state structure (4 steps), model step (9 steps), tool step (8 steps), routing logic (5 steps), graph construction (11 steps), and testing (8 steps). Plan ensures state changes only in nodes, edges only route, and uses given helper functions.
**Decision:** Code generation plan complete and ready for approval.


## Code Generation Plan Approval, 2026-12-13T12:36:46Z
**Student said:** "proceed"
**Done:** Code generation plan approved.
**Decision:** Starting code implementation, beginning with Part 1 (Guard Implementation).
