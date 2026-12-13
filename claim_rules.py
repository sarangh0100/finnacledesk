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
    def _normalize_vendor(vendor: str) -> str:
        """Normalize vendor name: uppercase and collapse spaces."""
        return " ".join(vendor.split()).upper()

    def _rupees(amount: float) -> str:
        """Format currency as ₹2,500 or ₹2,500.50."""
        if float(amount).is_integer():
            return f"₹{amount:,.0f}"
        return f"₹{amount:,.2f}"

    # Step 3: Parse the claim's expense date
    expense_date = date.fromisoformat(claim["expense_date"])

    # Step 4: Build the duplicate-detection set
    earlier_set = set()
    for earlier in earlier_claims:
        norm_vendor = _normalize_vendor(earlier["vendor"])
        earlier_date = date.fromisoformat(earlier["expense_date"])
        earlier_set.add((norm_vendor, earlier_date))

    # Step 5: Initialize checks list
    checks = []

    # Step 6: FIN-001 meal limit check
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    amount = float(claim["amount"])
    
    if not grade or grade not in meal_limits:
        # Unknown grade
        fin001_passed = False
        fin001_checked = f"Grade '{grade}' not found in meal limits" if grade else "Grade is unknown"
    else:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"Amount {_rupees(amount)} against meal limit {_rupees(limit)} for grade {grade}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    })

    # Step 7: FIN-003 deadline check
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    fin003_checked = f"Expense age {age_days} days against deadline of {max_age_days} days"
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    })

    # Step 8: FIN-008 duplicate check
    claim_vendor_norm = _normalize_vendor(claim["vendor"])
    claim_pair = (claim_vendor_norm, expense_date)
    is_duplicate = claim_pair in earlier_set
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        fin008_checked = f"Duplicate found: {claim['vendor']} on {claim['expense_date']}"
    else:
        fin008_checked = f"No duplicate: {claim['vendor']} on {claim['expense_date']}"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": fin008_checked,
        "passed": fin008_passed
    })

    # Step 9: Determine decision and decided_by
    if not fin008_passed:
        # Duplicate takes priority
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Deadline failure
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        # All three checks passed
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed or any unclear case
        decision = "manager_review"
        decided_by = ""

    # Step 10: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
