# Requirement Verification Questions - Module 3a

## Question 1: Date field for sorting
When the requirement says "newest first", should the tool sort by `submitted_on` (when the employee submitted the claim) or by `expense_date` (when the expense occurred)?

A. Sort by `submitted_on` (submission date) - **RECOMMENDED** because this shows the most recent activity  
B. Sort by `expense_date` (expense occurrence date)  
C. Sort by both: `submitted_on` first, then `expense_date` as a tiebreaker  
D. Other (please describe)

**Why recommended:** The test file checks claim order EXP-0031 before EXP-0027 for E012. Looking at the data: EXP-0031 submitted on 2026-12-02, EXP-0027 submitted on 2026-11-21. This confirms sorting by `submitted_on` descending.

[Answer]:Sort by `expense_date` (expense occurrence date)

---

## Question 2: Return format for empty results
When an employee has no claims (like E999 in the test), should the tool return an empty list `[]` or an error message?

A. Return an empty JSON list `[]` - **RECOMMENDED** because it's the natural response and the test expects this  
B. Return an error message explaining no claims found  
C. Other (please describe)

**Why recommended:** The test `test_an_unknown_employee_gets_no_claims()` expects `[]` to be returned, not an error.

[Answer]: A

---

## Question 3: Error message for missing asker
When a call has no asker_id in _meta, what should the error message say?

A. "No asker_id provided in request metadata" - **RECOMMENDED** for clarity  
B. "Authentication required"  
C. "Missing employee identification"  
D. Other (please describe)

**Why recommended:** The test checks that the error message contains the word "asker" (lowercase), so this message is explicit and testable.

[Answer]: A & B

---

## Question 4: Amount field units
The CSV has amounts like 650, 900, 4200. Should the tool's description state these are in rupees, INR, or just "currency units"?

A. State "in rupees" - **RECOMMENDED** because the context mentions this is an Indian finance desk  
B. State "in INR"  
C. State "as numeric amounts" without currency  
D. Other (please describe)

**Why recommended:** The module prompt explicitly says "amounts in rupees" in the rules section.

[Answer]: C

---

## Assumptions

1. **CSV file location**: The tool will read from `data/expense_claims.csv` using a relative path from the project root.

2. **All CSV fields returned**: Each claim returned will include all 9 fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

3. **Field types**: All fields will be returned as strings (matching CSV format), including dates and amounts, since the tool returns JSON and the tests expect string dates like "2026-12-07".

4. **CSV parsing**: We'll use Python's standard `csv.DictReader` to read the expense_claims.csv file, similar to how handbook_search likely reads data.

5. **Logging approach**: Following the existing `search_handbook` pattern, we'll log at INFO level to stderr when the tool is called, noting which employee is asking.

6. **Empty decided_by field**: Some claims have an empty `decided_by` field (like EXP-0033). These will be returned as empty strings in the JSON.
