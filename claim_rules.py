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
    # Step 1: Parse the expense_date string to a datetime.date object
    from datetime import datetime
    expense_date = datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()
    
    # Step 2: Build a set of normalized (vendor, date) pairs for duplicate detection
    def normalize_vendor(vendor: str) -> str:
        """Normalize vendor: uppercase, collapse multiple spaces to one."""
        return " ".join(vendor.strip().upper().split())
    
    earlier_set = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # Initialize the checks list
    checks = []
    
    # Step 3: Check FIN-008 duplicate rule
    normalized_vendor = normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": "",  # Will fill this in Step 5
        "passed": True  # Will update in Step 5
    })
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": "",  # Will fill this in Step 4
        "passed": True  # Will update in Step 4
    })
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']}" + (
            f" matches earlier claim" if is_duplicate else " is unique"
        ),
        "passed": not is_duplicate
    })
    
    if is_duplicate:
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    
    # Step 4: Check FIN-003 deadline rule
    days_old = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    within_deadline = days_old <= max_age_days
    checks[1]["checked"] = f"{days_old} days old (expense {claim['expense_date']}, today {today}), limit {max_age_days} days"
    checks[1]["passed"] = within_deadline
    
    if not within_deadline:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    
    # Step 5: Check FIN-001 meal limit rule
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    amount = float(claim["amount"])
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        within_limit = amount <= limit
        checks[0]["checked"] = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
        checks[0]["passed"] = within_limit
    else:
        checks[0]["checked"] = f"grade '{grade}' not found in meal limits"
        checks[0]["passed"] = False
    
    # Step 6: Decide the final decision
    if all(c["passed"] for c in checks):
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
    else:
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
