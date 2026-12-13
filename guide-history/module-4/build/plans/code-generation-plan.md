# Code Generation Plan: Module 4 — decide_claim()

## Steps

- [x] **Step 1:** Parse the claim's `expense_date` from string to `date` object using `date.fromisoformat(claim["expense_date"])`.

- [x] **Step 2:** Build the duplicate-detection set from `earlier_claims`. For each earlier claim, normalize the vendor with `" ".join(vendor.split()).lower()`, parse the expense_date to a `date`, and add the `(normalized_vendor, date)` pair to a set.

- [x] **Step 3:** Normalize the current claim's vendor the same way: `normalized_vendor = " ".join(claim["vendor"].split()).lower()`.

- [x] **Step 4:** Check FIN-001 (meal limit). Get the limit from `rules["meal_limit"].get(claim["grade"])`. If the grade is not in the dict or the limit is `None`, the check fails. Otherwise, compare `claim["amount"] <= limit`. Build the check dict with `rule_id="FIN-001"`, `name="Meal limit for grade X"`, `checked="₹X,XXX against limit of ₹X,XXX for grade X"`, and `passed=True/False`.

- [x] **Step 5:** Check FIN-003 (deadline). Calculate the age: `age_days = (today - expense_date_as_date).days`. Compare `age_days <= rules["max_age_days"]`. Build the check dict with `rule_id="FIN-003"`, `name="Expense within 30 days"`, `checked="X days old (expense date YYYY-MM-DD, today YYYY-MM-DD)"`, and `passed=True/False`.

- [x] **Step 6:** Check FIN-008 (duplicate). Check if `(normalized_vendor, expense_date_as_date)` is in the earlier claims set. Build the check dict with `rule_id="FIN-008"`, `name="Not a duplicate"`, `checked="vendor and date against X earlier claims"` (or "matched earlier claim: vendor on YYYY-MM-DD" if duplicate found), and `passed=True/False`.

- [x] **Step 7:** Build the checks list with the three check dicts in order: FIN-001, FIN-003, FIN-008.

- [x] **Step 8:** Decide the outcome. If FIN-008 failed (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`. Else if FIN-003 failed (late), return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`. Else if all three passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`. Otherwise (FIN-001 failed or any other issue), return `{"decision": "manager_review", "decided_by": "", "checks": checks}`.

- [x] **Step 9:** Remove the `raise NotImplementedError` line.

- [ ] **Step 10:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass.

- [ ] **Step 11:** Run `uv run pytest` and verify all earlier module tests still pass.

- [ ] **Step 12:** Run the chat page route test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, and verify the response is "Approved automatically (AUTO-001)".

- [ ] **Step 13:** Run `uv run check.py` and verify every line passes.

## Implementation notes

- **Rupee formatting for the FIN-001 check:** Use `f"₹{amount:,.0f}"` if the amount is an integer, else `f"₹{amount:,.2f}"`. This matches the format in `claim_decision.py`.

- **Vendor normalization:** `" ".join(vendor.split()).lower()` strips leading/trailing whitespace, collapses multiple internal spaces to one, and lowercases. Apply this to both the current claim and each earlier claim.

- **Date parsing:** `date.fromisoformat()` works for YYYY-MM-DD strings. No need for `strptime`.

- **Set lookup for duplicates:** Building the set once and checking membership is O(1) per claim, not O(n). With 1000 earlier claims, this is 1000x faster than a loop.

- **Decision priority:** Duplicate > deadline > all pass > manager review. The logic checks FIN-008 first in the decision, then FIN-003, then whether all three passed.
