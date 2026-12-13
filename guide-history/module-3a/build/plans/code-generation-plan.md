# Code Generation Plan - Module 3a: Get My Expense Claims Tool

## Steps

### Step 1: Create the empty Pydantic input model
- [x] Add `GetMyExpenseClaimsInput` class below the existing `SearchHandbookInput` class
- [x] Make it inherit from `BaseModel`
- [x] Add docstring: "The checked input of get_my_expense_claims. No fields: the model cannot specify an employee."
- [x] Add `pass` as the class body (no fields)

### Step 2: Create CSV reading helper function
- [x] Add `import csv` at the top with other imports
- [x] Add `from pathlib import Path` at the top (if not already present)
- [x] Create function `def read_expense_claims() -> list[dict[str, str]]:`
- [x] Add docstring explaining it reads and returns all claims from the CSV
- [x] Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to locate the CSV file
- [x] Open the CSV file and use `csv.DictReader` to parse it
- [x] Return `list(reader)` to convert all rows to a list of dictionaries

### Step 3: Create the tool function signature and asker validation
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Add comprehensive docstring with:
  - What the tool does (returns the calling employee's expense claims)
  - Input: explicitly state "Takes no input parameters"
  - Output: JSON list, newest first by expense_date
  - Fields: list all 9 fields with descriptions and formats (dates as YYYY-MM-DD, amounts in rupees)
- [x] First line of function: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Next: check if `asker_id is None`, if so raise `ValueError("No asker_id provided in request metadata. Authentication required.")`
- [x] Add logging: `logger.info("get_my_expense_claims called by %s", asker_id)`

### Step 4: Filter and sort claims
- [x] Call `all_claims = read_expense_claims()`
- [x] Filter: `my_claims = [c for c in all_claims if c["employee_id"] == asker_id]`
- [x] Sort by expense_date descending: `my_claims.sort(key=lambda c: c["expense_date"], reverse=True)`

### Step 5: Return JSON result
- [x] Return `json.dumps(my_claims, ensure_ascii=False)`
- [x] This matches the pattern used by `search_handbook`

### Step 6: Verify imports are complete
- [x] Ensure `import csv` is at the top
- [x] Ensure `from pathlib import Path` is at the top
- [x] All other needed imports (`json`, `logging`, `Context`, `FastMCP`, `BaseModel`, `Field`) already exist

## Verification After Each Step
- After completing all steps, run `uv run pytest tests/test_module3a.py -v` to verify all tests pass
- Then run `uv run tools_check.py --as E017` to manually verify E017 sees only EXP-0033
- Then run `uv run tools_check.py --as E012` to manually verify E012 sees EXP-0031 and EXP-0027
- Finally run `uv run check.py` to verify all project checks pass
