# Code Generation Plan: Module 4 — Claim Decision Logic

## Steps

### Step 1: Add import for regex
- [x] Add `import re` at the top of `claim_rules.py` for vendor normalization

### Step 2: Create vendor normalization helper
- [x] Write a local function inside `decide_claim()` to normalize vendor names:
  - Strip leading/trailing spaces
  - Convert to lowercase
  - Reduce multiple spaces to single space using `re.sub(r"\s+", " ", ...)`
  - Example: `"Cafe  Aroma "` → `"cafe aroma"`

### Step 3: Build duplicate detection set
- [x] Create a set of (normalized_vendor, expense_date) tuples from `earlier_claims`
- [x] Loop through `earlier_claims`, normalize each vendor, and add `(normalized_vendor, claim["expense_date"])` to the set
- [x] This runs once before checks, making the duplicate lookup O(1)

### Step 4: Parse expense date
- [x] Convert `claim["expense_date"]` string (YYYY-MM-DD format) to a `datetime.date` object using `date.fromisoformat()`
- [x] This allows date arithmetic for the age calculation

### Step 5: Implement FIN-001 check (meal limit)
- [x] Get the employee's grade from `claim["grade"]`
- [x] Try to get the limit from `rules["meal_limit"][grade]`
- [x] Handle missing or empty grade: if grade is `""` or not in the dictionary, the check fails
- [x] Compare `claim["amount"]` against the limit (pass if ≤ limit)
- [x] Build check dict with:
  - `rule_id`: `"FIN-001"`
  - `name`: `"Meal limit for grade"`
  - `checked`: e.g., `"₹2600 against ₹2500 limit for grade 3"` or `"no limit known for grade ''"`
  - `passed`: boolean

### Step 6: Implement FIN-003 check (deadline)
- [x] Calculate claim age: `(today - expense_date).days`
- [x] Compare against `rules["max_age_days"]` (30)
- [x] Pass if age ≤ 30 days, fail if > 30
- [x] Build check dict with:
  - `rule_id`: `"FIN-003"`
  - `name`: `"Within deadline"`
  - `checked`: e.g., `"2026-12-07 is 2 days old (limit: 30 days)"` or `"2026-11-08 is 31 days old (limit: 30 days)"`
  - `passed`: boolean

### Step 7: Implement FIN-008 check (duplicate)
- [x] Normalize the current claim's vendor
- [x] Check if `(normalized_vendor, claim["expense_date"])` exists in the duplicate set from Step 3
- [x] Pass if not in set (not a duplicate), fail if in set
- [x] Build check dict with:
  - `rule_id`: `"FIN-008"`
  - `name`: `"Not a duplicate"`
  - `checked`: e.g., `"('cafe aroma', '2026-12-07') against 2 earlier claims"` or `"no earlier claims"`
  - `passed`: boolean

### Step 8: Determine decision and decided_by
- [x] Collect the three checks into a list in order: [FIN-001, FIN-003, FIN-008]
- [x] Apply decision logic with priority:
  - If FIN-008 failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
  - Else if FIN-003 failed (deadline): `decision = "refused"`, `decided_by = "FIN-003"`
  - Else if FIN-001 failed (meal limit): `decision = "manager_review"`, `decided_by = ""`
  - Else all passed: `decision = "approved"`, `decided_by = "AUTO-001"`

### Step 9: Return the result dictionary
- [x] Return dict with three keys: `{"decision": ..., "decided_by": ..., "checks": [...]}`
- [x] Ensure all three checks are in the list, even if some failed

### Step 10: Run tests and verify
- [x] Run `uv run pytest tests/test_module4.py` and confirm all 11 tests pass
- [x] Run `uv run pytest` to confirm regression tests pass
- [x] Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
- [x] Run `uv run check.py` and confirm all checks pass
