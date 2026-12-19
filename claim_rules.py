"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name: lowercase, trim, collapse multiple spaces to one."""
    return re.sub(r"\s+", " ", (vendor or "").strip()).lower()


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
    # Build the duplicate set once: O(1) lookups for each check
    earlier_set = {
        (_normalize_vendor(c.get("vendor", "")), c.get("expense_date", ""))
        for c in earlier_claims
    }
    
    # Collect all three checks
    checks = []
    
    # FIN-001: Meal limit for grade
    grade = claim.get("grade", "").strip()
    amount = float(claim.get("amount", 0))
    meal_limits = rules.get("meal_limit", {})
    limit = meal_limits.get(grade)
    
    if limit is None:
        # No limit known for this grade
        fin001_passed = False
        if grade:
            checked_str = f"grade {grade} not found in meal limits"
        else:
            checked_str = "grade is empty, no limit available"
    else:
        fin001_passed = amount <= limit
        # Format as rupees: integer if whole number, otherwise two decimals
        if float(amount).is_integer():
            amount_str = f"₹{int(amount):,}"
        else:
            amount_str = f"₹{amount:,.2f}"
        if float(limit).is_integer():
            limit_str = f"₹{int(limit):,}"
        else:
            limit_str = f"₹{limit:,.2f}"
        checked_str = f"{amount_str} against the limit of {limit_str} for grade {grade}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_str,
        "passed": fin001_passed
    })
    
    # FIN-003: Deadline (30 days passes, 31 fails)
    expense_date_str = claim.get("expense_date", "")
    try:
        expense_date = date.fromisoformat(expense_date_str)
        age_days = (today - expense_date).days
        max_age = rules.get("max_age_days", 30)
        fin003_passed = age_days <= max_age
        checked_str = f"expense date {expense_date_str} is {age_days} days old (limit: {max_age})"
    except (ValueError, TypeError):
        # Invalid date format
        fin003_passed = False
        checked_str = f"expense date '{expense_date_str}' is not a valid date"
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Submitted within deadline",
        "checked": checked_str,
        "passed": fin003_passed
    })
    
    # FIN-008: Duplicate check
    vendor = claim.get("vendor", "")
    normalized = _normalize_vendor(vendor)
    is_duplicate = (normalized, expense_date_str) in earlier_set
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        checked_str = f"vendor '{vendor.strip()}' on {expense_date_str} matches an earlier claim"
    else:
        checked_str = f"vendor '{vendor.strip()}' on {expense_date_str} is not a duplicate"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": checked_str,
        "passed": fin008_passed
    })
    
    # Determine decision and decided_by with priority
    if not fin008_passed:
        # Duplicate takes priority
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Deadline failure
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        # Over limit or no limit: manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All three passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
