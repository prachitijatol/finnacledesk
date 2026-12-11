# Execution Plan: Module 4 — Claim Decision Logic

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises `NotImplementedError`)

**Why:** This is the single deliverable for Module 4. The function signature and docstring are already defined; I'll implement the three rules (FIN-001, FIN-003, FIN-008) in pure Python.

**Changes:**
- Parse the expense_date string to a `datetime.date` object for age calculation
- Check FIN-001: compare amount against `rules["meal_limit"][grade]`, handling missing/empty grade
- Check FIN-003: calculate `(today - expense_date).days` and compare against `rules["max_age_days"]`
- Check FIN-008: build a set of (normalized_vendor, date) pairs from `earlier_claims`, then check if the current claim's (vendor, date) is in the set
- Normalize vendor names: `.strip().lower()` and reduce multiple spaces to one with `re.sub(r"\s+", " ", ...)`
- Build the checks list with descriptive "checked" strings showing the actual values compared
- Return the decision dict with "decision", "decided_by", and "checks" keys, following the priority: FIN-008 (duplicate) > FIN-003 (deadline) > manager_review > AUTO-001 (approved)

**Imports needed:** `re` for vendor normalization (datetime.date already imported)

## Tests to Run

### 1. Module 4 unit tests
**Command:** `uv run pytest tests/test_module4.py`

**Expected:** All 11 tests pass:
- `test_a_claim_that_passes_all_three_rules_is_approved()`
- `test_exactly_at_the_meal_limit_passes()`
- `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`
- `test_the_limit_depends_on_the_grade()`
- `test_no_known_limit_for_the_grade_goes_to_the_manager()`
- `test_thirty_days_old_passes()`
- `test_thirty_one_days_old_is_refused_by_fin_003()`
- `test_a_duplicate_is_refused_by_fin_008()`
- `test_same_vendor_on_another_day_is_not_a_duplicate()`
- `test_a_duplicate_wins_over_the_deadline()`
- `test_each_check_says_what_was_compared()`

### 2. All tests (regression)
**Command:** `uv run pytest`

**Expected:** Every test from earlier modules (1, 2, 3a, 3b) still passes, plus the new module 4 tests

### 3. Integration test through the chat flow
**Commands:**
1. `uv run ask.py --receipt receipts/RC-14.png --as E012` (upload and read receipt)
2. `uv run ask.py "Yes, file it" --as E012` (confirm and file)

**Expected:** Second command outputs "Approved automatically (AUTO-001)" because RC-14 is a valid meal receipt for E012 within all limits

### 4. Code quality
**Command:** `uv run check.py`

**Expected:** All linting and formatting checks pass (no errors)

## What I Will Not Do

- **Not changing** `claim_decision.py` — it already gathers data and calls `decide_claim()`, then applies the desk's AUTO-001 guardrails
- **Not changing** `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py` — these are given and work
- **Not changing** `tests/test_module4.py` — this file is locked
- **Not adding** new rules beyond FIN-001, FIN-003, FIN-008
- **Not implementing** AUTO-001 checks (category, receipt text, approval limit) — `claim_decision.py` already does this
- **Not adding** configuration files, database migrations, or UI changes

## Work Estimate

**One unit of work:** Implement `decide_claim()` in `claim_rules.py`

This is a single, focused function with clear inputs and outputs. The logic is straightforward: three sequential checks, each recording what was compared, then a decision based on which checks passed. The tests define the exact behavior, so the implementation is deterministic.
