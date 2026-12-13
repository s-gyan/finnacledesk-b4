# Execution Plan - Module 3a: Get My Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Create a Pydantic input model `GetMyExpenseClaimsInput` with no fields (empty class with `pass`)
- Create a helper function to read and parse `data/expense_claims.csv`
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes only `ctx: Context` as parameter (no other inputs)
  - Reads `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raises an error if `asker_id` is None
  - Reads all claims from CSV
  - Filters claims where `employee_id` matches `asker_id`
  - Sorts filtered claims by `expense_date` descending
  - Returns JSON string of the claims list
  - Logs the call to stderr

## Tests to Run

### Existing locked tests (must pass):
1. `uv run pytest tests/test_module3a.py::test_the_tool_exists` - verifies tool is registered
2. `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` - verifies E017 sees only EXP-0033
3. `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` - verifies correct sort order
4. `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` - verifies all fields present
5. `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` - verifies empty input schema
6. `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` - verifies error when no asker
7. `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` - verifies empty list for E999

### Manual verification:
1. `uv run tools_check.py --as E017` - should list only EXP-0033
2. `uv run tools_check.py --as E012` - should list EXP-0031 and EXP-0027 in that order
3. `uv run check.py` - all checks must pass

## What We Will Not Do

- **Not changing** `mcp_runtime.py` - it already handles passing `asker_id` correctly
- **Not changing** `tests/test_module3a.py` - it's locked
- **Not changing** the CSV data files - they are given
- **Not adding** any other tools or features beyond `get_my_expense_claims`
- **Not creating** a database or index - read directly from CSV each time
- **Not caching** CSV data - keep it simple, read on every call
- **Not validating** employee_id format - just filter on exact string match
- **Not handling** CSV parsing errors beyond basic file reading (the given data is clean)

## Work Units

This is one unit of work:
1. Add the tool implementation to `server.py`
2. Run all tests to verify correct behavior
