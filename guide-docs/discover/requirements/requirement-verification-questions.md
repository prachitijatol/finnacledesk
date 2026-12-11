# Module 5: Requirement Verification Questions

Before writing the requirements, I need to clarify a few design choices:

## Question 1: Token validation error priority
When `check_token()` finds multiple problems (e.g., both invalid signature AND expired), which should it report?

**Options:**
- A. Invalid signature takes priority (security issue first)
- B. Expired takes priority (time-based rejection first)
- C. Check expiry first, then signature (cheaper check first)
- D. Other (please describe)

**Recommended:** A. Invalid signature takes priority
**Reasoning:** Security violations should be detected and reported before time-based rejections. This matches how the tests are structured - signature checks happen before expiry checks.

**Assumption:** The docstring says expired means "now is at or after the expiry", so expiry timestamp equals now counts as expired.

[Answer]:A, Invalid wins: check the form and the signature before the expiry. Sign the first three parts joined by dots, and compare signatures with hmac.compare_digest, never ==.

---

## Question 2: Token form validation details
The docstring says claim IDs "look like EXP-0035". Should `check_token()` validate the exact format or just check it has the right structure?

**Options:**
- A. Strict: claim ID must match pattern `EXP-\d+`
- B. Lenient: accept any claim ID in that position
- C. Validate against database: claim ID must exist
- D. Other (please describe)

**Recommended:** A. Strict pattern matching
**Reasoning:** The tests use `TOKEN_PATTERN` in `approvals.py` which enforces `EXP-\d+`, and the docstring specifically says IDs "look like EXP-0035", suggesting format validation.

**Assumption:** The decision must be exactly "approve" or "reject" (lowercase), and the expiry must be 1-12 digits (reasonable Unix timestamp range).

[Answer]:A

---

## Question 3: Empty or whitespace tokens
How should `check_token()` handle empty strings, whitespace-only strings, or None?

**Options:**
- A. Return ("invalid", "", "") immediately
- B. Strip whitespace, then validate
- C. Treat whitespace as part of the token to validate
- D. Other (please describe)

**Recommended:** A. Return invalid immediately
**Reasoning:** Empty or None tokens are clearly invalid. The test file has `check_token("")` returning invalid. Handling this early prevents downstream errors.

**Assumption:** `approvals.py` calls `token.strip()` before passing to our function, so we should handle empty strings but not worry about surrounding whitespace.

[Answer]:A

---

## Question 4: Record decision return value semantics
Should `record_decision()` return True/False based solely on the UPDATE row count, or should it validate inputs first?

**Options:**
- A. Return True if UPDATE affected 1 row, False if 0 rows, regardless of why
- B. Validate claim_id format first, raise exception if invalid
- C. Check if claim exists first, return False if not found
- D. Other (please describe)

**Recommended:** A. Trust the UPDATE row count
**Reasoning:** The function's contract says "Return True if this click was first" - it's focused on the race condition, not input validation. The caller (`approvals.py`) handles validation. The WHERE clause naturally returns 0 rows for missing/wrong claims.

**Assumption:** `record_decision()` doesn't commit, as stated in the rules. `approvals.py` manages the transaction.

[Answer]:A, record_decision() is one UPDATE with WHERE claim_id = ? AND status = 'manager_review', and the row count says whether it changed a row. No separate read first. approvals.py commits; record_decision() doesn't.

---

## Question 5: Signature comparison timing
The rules require `hmac.compare_digest()` for constant-time comparison. Should we validate other token parts before or after the signature?

**Options:**
- A. Validate format first (cheaper), then compare signature
- B. Compare signature first, then validate format
- C. Validate everything, then compare signature only if other checks pass
- D. Other (please describe)

**Recommended:** A. Validate format first, then signature
**Reasoning:** If the token doesn't have 4 parts separated by dots, there's no signature to compare. Format validation prevents errors and is cheap. The timing attack concern applies to signature comparison, not format checks.

**Assumption:** We use `hmac.compare_digest()` only when comparing the computed signature against the provided one, not for other string comparisons.

[Answer]:A

---

## Question 6: Expiry boundary condition
The docstring says expired means "now is at or after the expiry". Should now == expiry be treated as expired?

**Options:**
- A. Yes, `now >= expiry` means expired
- B. No, only `now > expiry` means expired
- C. Add a grace period of a few seconds
- D. Other (please describe)

**Recommended:** A. Yes, at or after means expired
**Reasoning:** The docstring explicitly says "at or after", and the test has `check_token(make_token(..., NOW), KEY, NOW)[0] == "expired"` confirming that now == expiry counts as expired.

**Assumption:** The `now` parameter is Unix timestamp in seconds (int), matching how `approvals.py` calls `int(_now().timestamp())`.

[Answer]:A, No: at or after the expiry it is expired.

---

## Assumptions Summary

1. Token format: `claim_id.decision.expiry.signature` with exactly 4 parts
2. Claim ID pattern: `EXP-` followed by digits
3. Decision: exactly "approve" or "reject" (lowercase)
4. Expiry: 1-12 digit Unix timestamp
5. Signature: exactly 64 lowercase hexadecimal characters
6. HMAC-SHA256 produces 32 bytes = 64 hex characters
7. The secret key is 32 bytes (as created by `approvals.py`)
8. Database has `claims` table with `claim_id`, `status`, `decided_by` columns
9. Status transitions: `manager_review` → `approved` or `rejected`
10. The `decided_by` column is set to 'manager' when recording a decision
