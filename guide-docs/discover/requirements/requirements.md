# Requirements - Module 3a: Get My Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` to the FinnacleDesk server that returns only the expense claims belonging to the employee who is asking, with no way for the AI model to request another employee's data.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns all expense claims for the employee identified in the request metadata, filtered by matching `employee_id` in the CSV to the `asker_id` from the request.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` verifies that E017 sees only claim EXP-0033.

### FR2: Sort claims newest first by expense date
Claims are sorted by `expense_date` in descending order (most recent expense first).

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` verifies E012's claims return as [EXP-0031, EXP-0027], where EXP-0031 has expense_date 2026-12-02 and EXP-0027 has expense_date 2026-11-20.

### FR3: Return complete claim data as JSON
Each claim includes all 9 fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are in YYYY-MM-DD format, amounts are numeric values.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` verifies all 8 required fields are present and expense_date format is correct.

### FR4: Return empty list for unknown employees
When an employee has no claims (or the employee_id doesn't exist), return an empty JSON list `[]`, not an error.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` verifies E999 receives `[]`.

## Guardrails

### G1: Zero inputs - model cannot specify an employee
The tool accepts no parameters at all. This prevents the AI model from requesting another employee's claims. A Pydantic model with no fields validates the empty input.

**How enforced:** The tool function signature has no parameters beyond `ctx: Context`. The Pydantic input schema has no properties.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties.

### G2: Asker identity comes from system metadata only
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr()`, never from tool arguments. If no asker_id is present, the tool raises an error immediately.

**How enforced:** Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` and raise an error if None.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` verifies that a call without asker_id fails with an error message containing "asker".

### G3: No standard output pollution
The MCP server communicates over stdout, so the tool must not print anything to stdout. All logging goes to stderr only.

**How enforced:** Use `logger.info()` which writes to stderr, never use `print()`.

**Test:** `uv run tools_check.py --as E017` and `uv run pytest` both succeed, confirming stdout is not corrupted.

## Success Criteria Summary
1. All tests in `tests/test_module3a.py` pass
2. `uv run tools_check.py --as E017` returns only EXP-0033
3. `uv run tools_check.py --as E012` returns only E012's claims
4. `uv run check.py` passes all checks
