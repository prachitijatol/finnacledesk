# Requirement Verification Questions - Module 3a

## Question 1: How should the tool handle CSV parsing errors?

If `data/expense_claims.csv` is missing or malformed, should the tool:

A. Raise an error with a clear message (recommended)  
B. Return an empty list  
C. Log a warning and return an empty list  
D. Other (please describe)

**Recommendation:** A - Raise an error. A missing or corrupt CSV is a system problem that the AI can't work around, so the error should surface clearly.

[Answer]:A

---

## Question 2: What fields from the CSV should be included in the returned JSON?

Looking at `expense_claims.csv`, each claim has: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

Should the tool return:

A. All fields from the CSV (recommended)  
B. Only claim_id, expense_date, vendor, amount, status, submitted_on (the most relevant for employees)  
C. All fields except decided_by (which may be internal-only)  
D. Other (please describe)

**Recommendation:** A - All fields. The test checks for all 8 fields, and more data is better for the AI to work with. The employee owns their claim, so they should see everything about it.

[Answer]:A, Every column in data/expense_claims.csv.

---

## Question 3: How should dates be formatted in the returned JSON?

The CSV has dates as YYYY-MM-DD. Should the tool:

A. Keep them as YYYY-MM-DD strings (recommended)  
B. Convert to ISO 8601 with time (YYYY-MM-DDTHH:MM:SSZ)  
C. Convert to Python date objects (which JSON serializes as YYYY-MM-DD)  
D. Other (please describe)

**Recommendation:** A - Keep as YYYY-MM-DD strings. The module rules say "dates as YYYY-MM-DD", the test checks this format, and there's no time component in the CSV.

[Answer]:A, YYYY-MM-DD, as in the file.

---

## Question 4: How should amounts be represented?

The CSV has amounts as integers (650, 900, etc.). Should the tool return them as:

A. Numbers (int or float) (recommended)  
B. Strings with "INR" or "₹" prefix  
C. Numbers with a separate "currency" field set to "INR"  
D. Other (please describe)

**Recommendation:** A - Numbers. The module rules say "amounts in rupees", so the unit is known. The test expects a number. Keep it simple.

[Answer]:A, As whole numbers, as they are in the file, with no ₹ sign.

---

## Question 5: What should "newest first" mean?

Should claims be sorted by:

A. `expense_date` descending (the date the expense happened) (recommended)  
B. `submitted_on` descending (the date the claim was filed)  
C. Other (please describe)

**Recommendation:** A - `expense_date` descending. That's what an employee cares about: "my most recent expenses". The test for E012 expects EXP-0031 (expense_date 2026-12-02) before EXP-0027 (expense_date 2026-11-20).

[Answer]:A, The expense date, so 'my last claim' is the first one.

---

## Question 6: If the employee_id in the asker doesn't exist in employees.csv, is that an error?

Should the tool:

A. Return an empty list (recommended)  
B. Raise an error saying the employee is not found  
C. Other (please describe)

**Recommendation:** A - Return an empty list. The test `test_an_unknown_employee_gets_no_claims` expects this. An unknown employee just has no claims, which is a valid result.

[Answer]:A

---

## Assumptions

Based on the given files and tests, I'm assuming:

1. **CSV location:** The CSVs are at `data/expense_claims.csv` relative to the server's working directory (the project root).

2. **CSV encoding:** The CSVs use UTF-8 encoding (the standard for Python 3 and what `ensure_ascii=False` in search_handbook suggests).

3. **No authentication beyond asker_id:** The request's `_meta.asker_id` is trusted as the authenticated employee. This tool doesn't validate it against a session or token; that's the desk's job.

4. **Decided_by and submitted_on can be empty:** Looking at EXP-0033, `decided_by` is blank and `status` is "pending". The tool handles these as empty strings.

5. **All amounts are integers:** Every amount in the CSV is a whole number of rupees. If that changes, the code will still work (Python's csv reader treats them as strings, we'll parse as numbers).

6. **One module, one file change:** Only `finnacle_mcp_server/server.py` changes in this module. The CSV data is read-only. No new dependencies are needed beyond what's in pyproject.toml.
