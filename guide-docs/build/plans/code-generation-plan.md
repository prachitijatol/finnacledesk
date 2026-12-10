# Code Generation Plan - Module 3a

## Steps

### Step 1: Add required imports to server.py
- [x] Add `import csv` after the existing imports
- [x] Add `from pathlib import Path` after the existing imports

**Why:** `csv.DictReader` reads the expense claims CSV, and `Path` builds the file path in a cross-platform way.

---

### Step 2: Define the empty input model
- [x] Add `class GetMyExpenseClaimsInput(BaseModel): pass` after the existing `SearchHandbookInput` class

**Why:** This Pydantic model enforces that the tool takes zero arguments. The model can't pass an employee_id even if prompted to, which is the primary security control.

---

### Step 3: Define the tool function signature and docstring
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model explaining:
  - What the tool returns (the authenticated employee's expense claims)
  - That it takes no input
  - Each field in the returned JSON and its format (dates as YYYY-MM-DD, amounts as numbers in rupees)
  - The sort order (newest expense_date first)

**Why:** The docstring is what the AI model sees when deciding whether to use this tool. It must be clear and complete so the agent (in Module 3b) knows when to call it and what to expect.

---

### Step 4: Get and validate the asker_id
- [x] Call `asker_id = asker_id_from(ctx)` to read who is asking from the request metadata
- [x] Check `if asker_id is None:` and raise `ValueError("No asker_id in request metadata")`
- [x] Log with `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** This is the second security control: the tool refuses to run if it doesn't know who is asking. Without an authenticated asker, returning any claims would be a data leak.

---

### Step 5: Read and parse the CSV file
- [x] Build the file path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read with `csv.DictReader`: `with open(csv_path, encoding="utf-8") as f: reader = csv.DictReader(f)`
- [x] Convert to list: `all_claims = list(reader)`

**Why:** `Path(__file__).parent.parent` goes from server.py up to the project root where data/ lives. DictReader gives us dicts with the CSV headers as keys, which is exactly what we need for JSON output.

---

### Step 6: Filter claims for the authenticated employee
- [x] Filter the list: `my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]`

**Why:** This is where we enforce "an employee sees only their own claims". Every row is checked against the authenticated asker_id.

---

### Step 7: Convert amount field to number
- [x] For each claim in my_claims, convert: `claim["amount"] = int(claim["amount"])`

**Why:** The CSV stores amounts as strings ("650", "900"). The requirements say amounts should be numbers in rupees, and the test expects a numeric field.

---

### Step 8: Sort claims newest first by expense_date
- [x] Sort: `my_claims.sort(key=lambda c: c["expense_date"], reverse=True)`

**Why:** "Newest first" means most recent expense_date at the top of the list. The test for E012 expects EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

---

### Step 9: Return as JSON string
- [x] Return: `return json.dumps(my_claims, ensure_ascii=False)`

**Why:** MCP tools return strings. `ensure_ascii=False` allows Unicode characters in vendor names (matches the pattern from search_handbook). The runtime will parse this JSON on the other side.

---

## Verification After Code

After writing the code, I will:

1. Run `uv run pytest tests/test_module3a.py` and confirm all 7 tests pass
2. Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033
3. Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 and EXP-0027 in that order
4. Run `uv run check.py` and confirm every line passes
5. Review the code for any `print()` statements (must be none)
6. Confirm no changes to given files (mcp_runtime.py, test file, CSVs)
