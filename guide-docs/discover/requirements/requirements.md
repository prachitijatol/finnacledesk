# Requirements - Module 3a: The Claims Tool

## Goal

Add `get_my_expense_claims` to the MCP server so the AI agent (in Module 3b) can retrieve an employee's own expense claims. The tool must enforce the core security rule: an employee sees only their own claims, never anyone else's, because the tool reads who is asking from the system, not from the AI model.

## Functional Requirements

### FR1: Return claims for the authenticated employee only
**What:** The tool reads `data/expense_claims.csv`, filters to rows where `employee_id` matches the asker, and returns them as a JSON list.

**How:** Inside the tool, call `asker_id_from(ctx)` (the existing helper) to get `asker_id` from `ctx.request_context.meta`. Read the CSV with Python's `csv.DictReader`. Filter rows where `row["employee_id"] == asker_id`. Return the matching rows as a list of dicts.

**Tested by:** `test_an_employee_sees_only_their_own_claims` checks that E017 gets only EXP-0033. `test_claims_come_newest_first` checks E012 gets only their two claims.

---

### FR2: Sort claims newest first by expense date
**What:** Claims are ordered by `expense_date` descending, so the most recent expense appears first in the list.

**How:** After filtering, sort the list with `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`.

**Tested by:** `test_claims_come_newest_first` checks E012's claims come as [EXP-0031 (2026-12-02), EXP-0027 (2026-11-20)], not the reverse.

---

### FR3: Include all CSV fields in the returned JSON
**What:** Each claim dict contains all eight fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

**How:** `csv.DictReader` produces dicts with the CSV headers as keys, so return them as-is. Convert `amount` from string to int with `int(row["amount"])`.

**Tested by:** `test_each_claim_has_the_described_fields` checks all eight fields exist and that `expense_date` is formatted as "2026-12-07".

---

### FR4: Take no input from the model
**What:** The tool accepts zero arguments, so the AI model has no way to specify an employee ID or name. This prevents prompt injection attacks where the model might be tricked into asking for someone else's claims.

**How:** Define an empty Pydantic model `class GetMyExpenseClaimsInput(BaseModel): pass` and use it as the tool's input schema. The `@mcp.tool()` decorator takes no parameters with actual annotations.

**Tested by:** `test_the_tool_takes_no_inputs` checks the tool's `inputSchema` has no properties.

---

### FR5: Reject calls with no authenticated asker
**What:** If `asker_id_from(ctx)` returns `None` (meaning the request has no `_meta.asker_id`), the tool raises a clear error instead of returning all claims or an empty list.

**How:** At the start of the tool, check `if asker_id is None: raise ValueError("No asker_id in request metadata")`.

**Tested by:** `test_a_call_with_no_asker_is_refused` checks that a call without `_meta` returns `isError=True` and the error message contains "asker".

---

### FR6: Return an empty list for unknown employees
**What:** If `asker_id` is provided but doesn't match any `employee_id` in the CSV (for example, "E999"), the tool returns `[]` instead of raising an error.

**How:** The filter naturally produces an empty list when no rows match.

**Tested by:** `test_an_unknown_employee_gets_no_claims` checks `claims_for("E999") == []`.

---

## Guardrails

### G1: The model never names the employee
The tool has zero inputs, enforced by an empty Pydantic model. The AI can't pass an `employee_id` argument even if prompted to. This is the primary defense against an employee tricking the AI into showing someone else's claims.

**Test:** Code review and `test_the_tool_takes_no_inputs`.

---

### G2: Who is asking comes from the system, never the model
The `asker_id` is read from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.call_tool()` sets based on the authenticated user. The tool never reads it from tool arguments, the message text, or any other source the model controls.

**Test:** Code review confirms `asker_id = asker_id_from(ctx)` and no other source.

---

### G3: No logging to standard output
The MCP protocol uses stdout for JSON-RPC messages. Any print() breaks the connection. All logging uses `logger.info()` or `logger.error()`, which write to stderr.

**Test:** Code review confirms no `print()` statements in the tool.

---

### G4: Only server.py changes
The given files (`mcp_runtime.py`, `tests/test_module3a.py`, `data/*.csv`) remain unchanged. If we add extra tests, they go in a new file like `tests/test_module3a_extra.py`.

**Test:** Execution plan review and git diff before commit.

---

## How requirements are tested

1. **Unit tests:** `uv run pytest tests/test_module3a.py` — all 7 tests pass

2. **Tool check for E017:** `uv run tools_check.py --as E017` prints one claim (EXP-0033) with employee_id="E017"

3. **Tool check for E012:** `uv run tools_check.py --as E012` prints two claims (EXP-0031, EXP-0027), both with employee_id="E012", newest first

4. **System check:** `uv run check.py` — every line prints PASS

5. **Key safety:** The staged file check finds no API keys: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` outputs nothing
