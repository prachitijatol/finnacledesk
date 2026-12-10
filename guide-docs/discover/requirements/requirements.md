# Requirements: Module 4 — Claim Decision Logic

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review, using three business rules in pure Python. The function must be testable and impossible to manipulate through AI prompting, because it receives only validated data as arguments—no external calls.

## Functional Requirements

### FR1: FIN-001 — Meal Limit by Grade
Check the claim amount against the meal limit for the employee's grade from the rules dictionary.

- **Pass:** Amount is at or below the limit for the grade (e.g., ₹2500 for grade 3)
- **Fail:** Amount exceeds the limit, or the grade has no known limit (empty string or missing from the dictionary)
- **Action on fail:** Decision is "manager_review" with decided_by ""
- **Test:** `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()`, `test_no_known_limit_for_the_grade_goes_to_the_manager()`

### FR2: FIN-003 — 30-Day Deadline
Check that the expense date is at most `max_age_days` (30) calendar days before today.

- **Pass:** Expense date is 0 to 30 days old (day 30 is the last valid day)
- **Fail:** Expense date is 31 or more days old
- **Action on fail:** Decision is "refused" with decided_by "FIN-003"
- **Date comparison:** Parse the expense_date string to a `datetime.date` object and subtract from today to get the age in days
- **Test:** `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()`

### FR3: FIN-008 — Duplicate Detection
Refuse if an earlier claim has the same vendor and expense date, with vendor names normalized to ignore capitals and extra spaces.

- **Pass:** No earlier claim matches (vendor, date)
- **Fail:** At least one earlier claim has the same normalized vendor and date
- **Action on fail:** Decision is "refused" with decided_by "FIN-008"
- **Vendor normalization:** Lower case, strip leading/trailing spaces, reduce runs of internal spaces to one (e.g., "Cafe  Aroma " becomes "cafe aroma")
- **Implementation:** Build a set of (normalized_vendor, date) tuples from earlier_claims once, then check membership in O(1) time
- **Test:** `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()`

### FR4: Decision and Priority
Run all three checks in order (FIN-001, FIN-003, FIN-008) and return the appropriate decision:

- **"approved"** with decided_by "AUTO-001" only if all three checks pass
- **"refused"** with decided_by "FIN-008" if duplicate (highest priority refusal)
- **"refused"** with decided_by "FIN-003" if past deadline and not a duplicate
- **"manager_review"** with decided_by "" for anything else (over limit, no known limit, or any ambiguous case)
- **Test:** `test_a_claim_that_passes_all_three_rules_is_approved()`, `test_a_duplicate_wins_over_the_deadline()`

### FR5: Check Trail
Each check records what was compared, so the decision is auditable:

- Each check is a dict: `{"rule_id": str, "name": str, "checked": str, "passed": bool}`
- The "checked" field must include the actual values compared (not empty), e.g., "₹2600 against ₹2500 limit for grade 3" or "2026-11-08 is 31 days old (limit: 30 days)"
- Return all three checks in the "checks" list, even if some fail
- **Test:** `test_each_check_says_what_was_compared()`

## Guardrails

**G1: Pure function — no external dependencies**
`decide_claim()` must not call AI models, read files, query databases, or check the system clock. All inputs arrive as arguments. This makes the function:
- **Testable:** Tests run instantly with controlled data
- **Safe:** No prompt injection risk; the function sees only validated data structures
- **Deterministic:** Same inputs always produce the same output

**Enforcement:** The function signature accepts `claim`, `rules`, `earlier_claims`, and `today` as arguments. No imports beyond `datetime.date` (already present), no `open()`, no network calls, no `datetime.now()`.

**G2: Defensive logic — anything unclear goes to manager review**
The function never approves a claim unless all three rules clearly pass. If the employee's grade is missing or unknown, if the amount is over the limit, or if any check is ambiguous, the decision is "manager_review", never "approved".

**Enforcement:** Check that the grade exists in `rules["meal_limit"]` before comparing the amount. If the grade key is missing or the grade string is empty, FIN-001 fails and the decision is "manager_review".

**G3: Duplicate detection is efficient**
With hundreds of earlier claims, checking each one in a loop would be slow. Build the set of (vendor, date) pairs once from `earlier_claims`, then check membership in O(1) time.

**Enforcement:** Create a set comprehension or loop that normalizes each vendor and pairs it with the date, before checking the current claim.

## How Each Requirement Will Be Tested

- **Unit tests:** `uv run pytest tests/test_module4.py` — 11 locked tests covering all rules, edge cases, and the check trail
- **Integration:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — the full flow from receipt to approval
- **Regression:** `uv run pytest` — all earlier modules' tests still pass
- **Linting:** `uv run check.py` — code style and type hints pass

## Out of Scope
- Changing any file other than `claim_rules.py`
- Modifying the locked test file `tests/test_module4.py`
- Adding new rules beyond FIN-001, FIN-003, FIN-008
- Implementing the desk's own guardrails (AUTO-001 checks for category, receipt text, approval limit) — these are already in `claim_decision.py`
