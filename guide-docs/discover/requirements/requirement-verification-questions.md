# Requirements Verification Questions: Module 4

## Question 1: Handling unknown or missing grades
When an employee's grade is empty or not found in the meal limit rules, should `decide_claim()` go to manager_review immediately or still check the other two rules (deadline and duplicate)?

**Options:**
- **A. Check all three rules, then manager_review (Recommended)** — The checks list shows the full picture, helping the manager see whether it's only the grade that's missing or if there are other problems too (late or duplicate).
- B. Go to manager_review immediately without checking deadline or duplicates — Faster but gives less information.
- C. Refuse the claim — Too strict; a person should decide.
- D. Other (please describe)

**Why I recommend A:** The function returns a checks list, so the caller (and later the manager) benefits from seeing all the facts. A claim with an unknown grade that is also 90 days old tells the manager something different from one that is only missing the grade.

**[Answer]:** A

---

## Question 2: Vendor normalization details
The spec says vendors match "ignoring capitals and extra spaces". Should we also trim leading and trailing spaces from each vendor before comparing?

**Options:**
- **A. Yes, trim and normalize (Recommended)** — `" Cafe  Aroma "` becomes `"cafe aroma"` for comparison. This is the most robust choice.
- B. Only collapse internal spaces, don't trim — `" Cafe  Aroma "` becomes `" cafe aroma "` with leading/trailing spaces kept.
- C. Use the vendor exactly as given in earlier_claims — Simplest but may miss duplicates if data has inconsistent spacing.
- D. Other (please describe)

**Why I recommend A:** Trimming is a standard normalization step and prevents duplicates from slipping through due to accidental spaces. The test file uses `"Cafe  Aroma "` (trailing space) which suggests trimming is expected.

**[Answer]: A
---

## Question 3: Date comparison for the deadline check
The deadline rule says "at most max_age_days old" and the test shows 30 days passes, 31 fails. Should the age calculation be `(today - expense_date).days <= max_age_days`?

**Options:**
- **A. Yes, `(today - expense_date).days <= max_age_days` (Recommended)** — Expense on day 0 (today) is 0 days old and passes; expense 30 days ago is 30 days old and passes; 31 days ago fails.
- B. `(today - expense_date).days < max_age_days` — Would make 30 days fail, contradicting the test.
- C. Convert both to strings and compare — Not recommended; the spec says compare as dates.
- D. Other (please describe)

**Why I recommend A:** This matches the test expectations and the plain English "at most 30 days old".

**[Answer]:A**

---

## Question 4: Order of checks and early exit
The spec says the three rules are "in this order" and "a duplicate wins over the deadline". Should `decide_claim()` check all three rules every time, or stop early when a refusal is found?

**Options:**
- **A. Check all three rules every time (Recommended)** — The checks list is complete, showing the manager or auditor every fact. The return still uses the first refusal (duplicate before deadline).
- B. Stop at the first failing rule — Faster but the checks list is incomplete.
- C. Only check rules until approval is impossible — Complex to implement.
- D. Other (please describe)

**Why I recommend A:** The docstring promises a checks list with all three rules, and the test `test_each_check_says_what_was_compared` checks that every result has three checks. Checking all three is simple and complete.

**[Answer]:A**

---

## Assumptions

I am assuming:

1. **The `claim` dict always has the five keys** (`employee_id`, `grade`, `vendor`, `expense_date`, `amount`) and they are never `None`. The given `claim_decision.py` builds the dict with these keys, so this is safe.

2. **`expense_date` in the claim is a string in YYYY-MM-DD format**, and I'll parse it with `date.fromisoformat()`. The test file uses strings like `"2026-12-07"`.

3. **`earlier_claims` is a list of dicts**, each with at least `vendor` and `expense_date` (also a YYYY-MM-DD string). The docstring says "each with vendor and expense_date".

4. **The `rules` dict always has the two keys** `"meal_limit"` (a dict of grade to float) and `"max_age_days"` (an int). The test file and `claim_decision.load_rules()` confirm this structure.

5. **The returned checks list has exactly three items**, one for each rule, in the order FIN-001, FIN-003, FIN-008. The test `test_a_claim_that_passes_all_three_rules_is_approved` checks `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`.

6. **I will not add logging, error handling for malformed input, or type validation** inside `decide_claim()`. The function is pure and trusts its caller. Any input validation happens in `claim_decision.py` before calling this function.
