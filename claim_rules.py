"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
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
    # Helper: normalize vendor name for comparison
    def normalize_vendor(vendor: str) -> str:
        """Lower case, strip spaces, reduce multiple spaces to one."""
        return re.sub(r"\s+", " ", (vendor or "").strip()).lower()
    
    # Build duplicate detection set once: (normalized_vendor, date) pairs
    earlier_set = {
        (normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }
    
    # Parse the expense date for date arithmetic
    expense_date = date.fromisoformat(claim["expense_date"])
    
    checks = []
    
    # FIN-001: Meal limit by grade
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    
    if grade and grade in meal_limits:
        limit = meal_limits[grade]
        amount = claim["amount"]
        fin001_passed = amount <= limit
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"₹{amount:,.2f} against ₹{limit:,.2f} limit for grade {grade}",
            "passed": fin001_passed
        })
    else:
        # No known limit for this grade
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"no limit known for grade '{grade}'",
            "passed": False
        })
    
    # FIN-003: Deadline (30 days max)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Within deadline",
        "checked": f"{claim['expense_date']} is {age_days} days old (limit: {max_age} days)",
        "passed": fin003_passed
    })
    
    # FIN-008: Duplicate check
    current_pair = (normalize_vendor(claim["vendor"]), claim["expense_date"])
    fin008_passed = current_pair not in earlier_set
    
    earlier_count = len(earlier_claims)
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"{current_pair} against {earlier_count} earlier claim{'s' if earlier_count != 1 else ''}" if earlier_count > 0 else "no earlier claims",
        "passed": fin008_passed
    })
    
    # Determine decision with priority: FIN-008 > FIN-003 > manager_review > AUTO-001
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not checks[0]["passed"]:  # FIN-001 failed
        decision = "manager_review"
        decided_by = ""
    else:
        # All three checks passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }

