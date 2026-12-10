# Requirements Verification Questions — Module 4

## Question 1: Date comparison boundary
When comparing the expense date to today's date for the 30-day rule, should a claim from exactly 30 days ago pass?

**A.** Yes, 30 days old passes (day 30 is the last valid day)  
**B.** No, 30 days old fails (only 0–29 days pass)  
**C.** The test shows "30 days old passes" and "31 days old fails", so day 30 is included  
**D.** Other (please describe)

**Recommended:** C — The test `test_thirty_days_old_passes()` checks `expense_date="2026-11-09"` against `today=2026-12-09`, which is exactly 30 days, and expects "approved". This confirms that `max_age_days: 30` means "at most 30 days old".

[Answer]:C

---

## Question 2: Vendor normalization details
When comparing vendor names for duplicates, what exact normalization should we apply?

**A.** Lower case, strip leading/trailing spaces, reduce multiple spaces to one  
**B.** Lower case only  
**C.** Strip spaces and lower case, but keep internal spaces as-is  
**D.** Other (please describe)

**Recommended:** A — The test shows `"Cafe  Aroma "` (double space inside, trailing space) matching `"CAFE AROMA"`, and the docstring says "ignoring capitals and extra spaces". The `claims_store.normalise_vendor()` function shows the pattern: `.strip()`, lower case, then `re.sub(r"\s+", " ", ...)` to reduce runs of spaces.

[Answer]:A

---

## Question 3: Check order and early exit
If a claim fails the duplicate check (FIN-008), should we still run FIN-001 and FIN-003 and record those checks, or stop immediately?

**A.** Run all three checks and record all results, then pick the refusal reason  
**B.** Stop at the first failure and record only checks done so far  
**C.** The docstring says "in this order" and the test shows all three checks in the result, so run all three  
**D.** Other (please describe)

**Recommended:** C — The test `test_a_claim_that_passes_all_three_rules_is_approved()` asserts `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`, which means all three checks must appear in the result. The order in the docstring (FIN-001, FIN-003, FIN-008) and the refusal priority (FIN-008 wins over FIN-003 in `test_a_duplicate_wins_over_the_deadline()`) tell us to run all checks but choose the refusal reason by rule priority.

[Answer]:C, Yes, record all three checks. If a claim is both a duplicate and late, refuse it under FIN-008.

---

## Question 4: Empty or missing grade
If the employee's grade is an empty string `""` or not in the meal_limit dictionary, what should decide_claim return?

**A.** "manager_review" with decided_by ""  
**B.** "refused" with decided_by "FIN-001"  
**C.** "approved" if the other checks pass (skip FIN-001)  
**D.** Other (please describe)

**Recommended:** A — The test `test_no_known_limit_for_the_grade_goes_to_the_manager()` checks `grade=""` and expects `"manager_review"`. The docstring says "anything not clearly fine goes to manager_review, never to approval: for example over the limit, or a grade with no limit on the rule card."

[Answer]:A

---

## Question 5: What to record in the "checked" field
Each check dictionary has a "checked" field that says what was compared. How detailed should it be?

**A.** A short phrase like "meal limit", "30-day deadline", "duplicate"  
**B.** The actual values compared, e.g. "₹2600 against ₹2500 limit for grade 3"  
**C.** The test `test_each_check_says_what_was_compared()` requires `check["checked"]` to be truthy (not empty), so include the actual values  
**D.** Other (please describe)

**Recommended:** C — The test asserts `check["checked"]` is truthy for every check, and says "what was compared". Looking at `claim_decision.py`, the checks there show examples like `"category read from the receipt: meal"` and `"₹1,200 against the limit of ₹2,000"`. We should include the actual values being compared so the trail is clear.

[Answer]:C

---

## Question 6: Refusal priority when multiple rules fail
If a claim is both a duplicate (FIN-008) and past the deadline (FIN-003), which decided_by should we return?

**A.** FIN-008 (duplicate wins)  
**B.** FIN-003 (deadline wins)  
**C.** The first one that failed in check order  
**D.** Other (please describe)

**Recommended:** A — The test `test_a_duplicate_wins_over_the_deadline()` explicitly checks this: a claim that is both duplicate and late should have `decided_by == "FIN-008"`. The docstring also says '"refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline', showing FIN-008 has priority.

[Answer]:A

---

## Assumptions

1. **Date objects:** The `expense_date` field in the claim dict is a string in "YYYY-MM-DD" format, and we convert it to a `datetime.date` object for comparison with the `today` argument (which is already a `date` object).

2. **Earlier claims structure:** Each dict in `earlier_claims` has at least `"vendor"` (string) and `"expense_date"` (string in "YYYY-MM-DD" format). We've confirmed this by reading `claims_store.py` which returns dicts with these fields.

3. **Rules structure:** The `rules` dict has `{"meal_limit": {grade: amount, ...}, "max_age_days": int}` as shown in the test file and loaded in `claim_decision.py`.

4. **Pure function:** No imports beyond `datetime.date` (already imported), no external calls, all logic in pure Python.

5. **Return shape:** The result dict has exactly three keys: `"decision"`, `"decided_by"`, `"checks"` (a list of check dicts, each with `"rule_id"`, `"name"`, `"checked"`, `"passed"`).
