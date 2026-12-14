# Execution Plan: Module 5

## Files to change
Only one file will be modified:

1. **`links.py`** - Replace the four `raise NotImplementedError()` statements with working implementations

## Implementation order

### 1. Implement `sign(payload: str, key: bytes) -> str`
This is the foundation for the other functions. It uses Python's `hmac` and `hashlib` modules to compute HMAC-SHA256 and return it as lowercase hex.

**Why first:** `make_token()` and `check_token()` both depend on this function.

### 2. Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`
Builds the token by joining the three parts with dots and appending the signature from `sign()`.

**Why second:** `check_token()` will need to verify tokens in the same format, so establishing the format first helps.

### 3. Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`
Validates the token format, extracts parts, checks the signature using `hmac.compare_digest()`, and checks expiry.

**Why third:** This is the most complex function with multiple validation steps. Having `sign()` working makes it easier to test the signature verification.

### 4. Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`
Executes one guarded UPDATE statement with a WHERE clause checking `status = 'manager_review'` and returns whether a row was updated.

**Why last:** This function is independent of the cryptographic functions and can be implemented separately.

## Tests to run

1. **`uv run pytest tests/test_module5.py`** - Run after each function to verify correctness incrementally
2. **`uv run pytest`** - Run after all functions are complete to ensure no regression in earlier modules
3. **`uv run check.py`** - Run at the end to verify code quality (formatting, type hints, linting)

## What will not be done

- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (these are given and locked)
- No new test files (the existing tests are sufficient; extra tests would be added only if testing edge cases beyond the requirements)
- No changes to database schema or migration scripts
- No changes to the web API routes or HTML pages
- No changes to `.gitignore` (already includes `data/approval.key`)
- No logging or debugging code in the final implementation

## Verification approach

After implementation, I will verify each function works by:
1. Running the locked tests in `tests/test_module5.py`
2. Testing the complete flow with `uv run approvals.py list` and `uv run approvals.py decide "<link>"`
3. Running all tests to ensure no regressions
4. Running the code quality checker

The module is complete when all five success criteria pass with real output quoted.
