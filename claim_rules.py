"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the claim's expense_date from string to date object
    expense_date_as_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build the duplicate-detection set from earlier_claims
    earlier_set = set()
    for earlier in earlier_claims:
        normalized_vendor = " ".join(earlier["vendor"].split()).lower()
        earlier_date = date.fromisoformat(earlier["expense_date"])
        earlier_set.add((normalized_vendor, earlier_date))
    
    # Step 3: Normalize the current claim's vendor
    normalized_vendor = " ".join(claim["vendor"].split()).lower()
    
    # Step 4: Check FIN-001 (meal limit)
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    amount = claim["amount"]
    
    if limit is not None:
        fin001_passed = amount <= limit
        amount_str = f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"
        limit_str = f"₹{limit:,.0f}" if float(limit).is_integer() else f"₹{limit:,.2f}"
        fin001_checked = f"{amount_str} against limit of {limit_str} for grade {grade}"
    else:
        fin001_passed = False
        amount_str = f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"
        fin001_checked = f"{amount_str} but no limit found for grade '{grade}'" if grade else f"{amount_str} but grade is unknown"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": f"Meal limit for grade {grade}" if grade else "Meal limit",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 5: Check FIN-003 (deadline)
    age_days = (today - expense_date_as_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": f"Expense within {max_age} days",
        "checked": f"{age_days} days old (expense date {expense_date_as_date}, today {today})",
        "passed": fin003_passed
    }
    
    # Step 6: Check FIN-008 (duplicate)
    is_duplicate = (normalized_vendor, expense_date_as_date) in earlier_set
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        fin008_checked = f"matched earlier claim: {claim['vendor']} on {expense_date_as_date}"
    else:
        fin008_checked = f"vendor and date against {len(earlier_claims)} earlier claims"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Step 7: Build the checks list
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Step 8: Decide the outcome
    if not fin008_passed:
        # Duplicate: refused by FIN-008
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not fin003_passed:
        # Past deadline: refused by FIN-003
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif fin001_passed and fin003_passed and fin008_passed:
        # All three rules pass: approved
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
    else:
        # Over limit or unknown grade: manager review
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
