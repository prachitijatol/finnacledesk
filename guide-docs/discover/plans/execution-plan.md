# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the `search_handbook` tool (around line 45, where the comment says "Module 3a: add the get_my_expense_claims tool below this line").

**Why:** This is the MCP server file where all tools are defined. The new tool follows the same pattern as `search_handbook`: a Pydantic input model, a decorated function with a docstring for the AI, and usage of `asker_id_from(ctx)`.

**Changes:**
- Add `import csv` at the top (after the existing imports)
- Add `from pathlib import Path` at the top
- Define `class GetMyExpenseClaimsInput(BaseModel)` with `pass` (no fields)
- Define `@mcp.tool()` function `get_my_expense_claims(ctx: Context) -> str`
- Inside: get asker_id, raise error if None, read CSV, filter by employee_id, sort by expense_date descending, return JSON

---

## Tests to Run

### 1. Unit tests (locked test file)
**Command:** `uv run pytest tests/test_module3a.py`

**Expected:** All 7 tests pass:
- `test_the_tool_exists`
- `test_an_employee_sees_only_their_own_claims`
- `test_claims_come_newest_first`
- `test_each_claim_has_the_described_fields`
- `test_the_tool_takes_no_inputs`
- `test_a_call_with_no_asker_is_refused`
- `test_an_unknown_employee_gets_no_claims`

---

### 2. Tool check for E017
**Command:** `uv run tools_check.py --as E017`

**Expected:** Prints "Claims for E017: 1" and shows one claim (EXP-0033) with all fields, including `"employee_id": "E017"` and `"expense_date": "2026-12-07"`.

---

### 3. Tool check for E012
**Command:** `uv run tools_check.py --as E012`

**Expected:** Prints "Claims for E012: 2" and shows two claims in newest-first order: EXP-0031 (2026-12-02) then EXP-0027 (2026-11-20), both with `"employee_id": "E012"`.

---

### 4. System verification
**Command:** `uv run check.py`

**Expected:** All 8 checks pass (every line prints PASS). This confirms the desk still works end-to-end with the new MCP server code.

---

## What We Will NOT Do

1. **No changes to the chat page or handler:** This module adds the tool only. Module 3b (later) will build the agent that decides when to call it.

2. **No changes to given files:** `mcp_runtime.py`, `tests/test_module3a.py`, and the CSV files remain unchanged.

3. **No new dependencies:** Everything needed (csv, pathlib, json) is in Python's standard library. The `mcp` version stays at 1.30.0.

4. **No data validation beyond the basics:** We don't check if expense_date is a valid date format or if amount is positive. The CSV is trusted internal data, and the tests show it's well-formed.

5. **No authentication logic:** The tool trusts that `_meta.asker_id` is correctly set by `mcp_runtime.py`. Validating the asker against a session or token is the desk's responsibility, not the tool's.

---

## Estimated Scope

**One unit of work:** Add one tool function to one file, following an existing pattern. This is a small, focused change.

**Risk:** Low. The pattern is proven (search_handbook), the tests are locked and comprehensive, and the CSV reading is straightforward Python standard library code.
