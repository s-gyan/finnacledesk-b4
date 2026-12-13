# Execution Plan: Module 4 — Claim Decision in Code

## Files to change

### 1. `claim_rules.py`
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules.

**What changes:**
- Parse the claim's `expense_date` string to a `date` object
- Build a set of normalized `(vendor, date)` pairs from `earlier_claims` for duplicate detection
- Check FIN-001: compare the claim amount against the meal limit for the employee's grade
- Check FIN-003: compare the expense date against today minus 30 days
- Check FIN-008: check if the normalized `(vendor, date)` pair is in the earlier claims set
- Build the checks list with three entries, one for each rule
- Decide the outcome based on which rules passed: duplicate → refused (FIN-008), late → refused (FIN-003), all pass → approved (AUTO-001), otherwise → manager_review

**What does not change:**
- The function signature and docstring (they are the contract)
- The import statement (only `datetime.date` is needed, already imported)

## Tests to run

### 1. `uv run pytest tests/test_module4.py`
The 11 locked tests that cover all three rules, edge cases (exactly at limit, one over, 30 days vs 31 days), and the checks list structure.

### 2. `uv run pytest`
All tests from earlier modules, to confirm nothing broke.

### 3. Chat page route test: file receipt RC-14 as E012
```
uv run ask.py --receipt receipts/RC-14.png --as E012
uv run ask.py "Yes, file it" --as E012
```
Expected: "Approved automatically (AUTO-001)"

This tests the full flow: receipt reading, the confirm step, calling `decide_claim()`, then `claim_decision.decide()` applying the desk's guardrails, and finally storing the claim.

### 4. `uv run check.py`
Code quality checks (the project's linter and formatter).

## What will not be done

- **No changes to the given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or `tests/test_module4.py` are given and work. They stay as they are.
- **No new test file for now:** The 11 locked tests are enough to prove correctness. If useful, I can suggest an extra test at Finish (for example, testing a claim with multiple earlier claims to verify the set lookup is efficient), but I won't build it in this module.
- **No error handling for malformed input inside `decide_claim()`:** The function is pure and trusts its caller. If the grade is not in the limits, the check fails and the claim goes to manager_review; that's the design. Input validation (for example, checking that `amount` is a positive number) happens in `claim_decision.py` before calling this function.
- **No logging or print statements:** The function returns a structured result; logging belongs in the caller if needed.

## Summary

One function in one file: fill in `decide_claim()` in `claim_rules.py` with about 40-50 lines of Python. The logic is straightforward: normalize vendors, parse dates, check three rules, build the checks list, decide the outcome. The tests will confirm it works, and the chat page route test will prove the full flow from receipt photo to approved claim.
