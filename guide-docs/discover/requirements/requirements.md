# Requirements: Module 4 — Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or sent to a manager, using three financial rules applied in pure Python without any AI call, file access, or database query.

## Functional Requirements

### FR1: Apply FIN-001 meal limit by employee grade
Check that the claim amount is at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500. If the grade is empty or not in the limits, the check fails (manager decides). Exactly at the limit passes; one rupee over fails.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Apply FIN-003 deadline (30 days)
Check that the expense date is at most 30 days before today (the `today` argument, not the system clock). An expense 30 days old passes; 31 days old is refused with `decided_by` set to `"FIN-003"`. Compare the dates as `datetime.date` objects, not as text.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Apply FIN-008 duplicate detection
Refuse the claim if any earlier claim from this employee has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: `"Cafe  Aroma "` and `"CAFE AROMA"` are the same. Build a set of normalized `(vendor, date)` pairs once from `earlier_claims`, so each duplicate check is a single lookup. A duplicate is refused with `decided_by` set to `"FIN-008"`.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Decide the outcome
- If the claim is a duplicate (FR3 fails), refuse it with `decided_by = "FIN-008"`.
- Else if the claim is past the deadline (FR2 fails), refuse it with `decided_by = "FIN-003"`.
- Else if all three rules pass, approve it with `decided_by = "AUTO-001"`.
- Otherwise (over the meal limit or no limit for the grade), send it to manager review with `decided_by = ""`.

A duplicate wins over the deadline: if both fail, the decision is `"FIN-008"`.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`

### FR5: Return complete checks
Return a list of three checks, one for each rule in order (FIN-001, FIN-003, FIN-008). Each check records the `rule_id`, a plain-English `name`, what was compared in `checked`, and whether it `passed` (a boolean). The checks list is always complete, even when the claim is refused, so the manager or auditor sees all the facts.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` (checks the list of rule IDs), `test_each_check_says_what_was_compared`

## Guardrails

### GR1: No AI call, no file, no database, no clock inside decide_claim
The function is pure: it uses only its four arguments. No call to Gemini, no reading from `rule_card.csv` or the claims database, no `datetime.now()`. This design makes the function easy to test and impossible for an attacker to manipulate by crafting receipt text that tries to give orders.

**How enforced:** The function signature takes `rules`, `earlier_claims`, and `today` as arguments. The code will not import `claims_store`, `app_now`, or any file or network module.

### GR2: Anything not clearly fine goes to manager review, never to approval
If the grade is unknown, or the grade has no limit in the rules, the function sends the claim to `"manager_review"`, not to `"approved"`. Automatic approval happens only when all three rules pass and the facts are complete.

**How enforced:** The meal-limit check will fail (passed = False) if the grade is not in `rules["meal_limit"]`, and the decision logic will then return `"manager_review"`.

### GR3: Dates are compared as date objects, never as text
Parsing `"2026-12-07"` as text would make `"2026-12-07" < "2026-12-08"` true by luck of alphabetical order, but would break with different formats or time zones. The code will parse `expense_date` with `date.fromisoformat()` and compare the resulting `date` objects.

**How enforced:** Parse the claim's `expense_date` string to a `date`, and compare `(today - expense_date).days <= rules["max_age_days"]`.

### GR4: Vendor normalization is consistent
Build the duplicate-detection set by normalizing each vendor (strip whitespace, collapse internal spaces to one, lowercase). Apply the same normalization to the claim's vendor before checking. This ensures `"Cafe  Aroma "` and `"CAFE AROMA"` are recognized as the same.

**How enforced:** Use `" ".join(vendor.split()).lower()` to normalize. The `split()` with no argument strips leading/trailing whitespace and collapses internal spaces; `lower()` handles capitals.

## Success Criteria

1. All 11 tests in `tests/test_module4.py` pass.
2. The earlier modules' tests still pass (`uv run pytest`).
3. Filing receipt RC-14 as employee E012 through the chat page results in automatic approval (AUTO-001).
4. `uv run check.py` passes every line.
