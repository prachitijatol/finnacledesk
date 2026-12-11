# Module 5: Execution Plan

## Files to Change

### 1. `links.py` (modify)
Implement the four functions that are currently raising `NotImplementedError`:

**Function 1: `sign(payload: str, key: bytes) -> str`**
- Import `hmac` and `hashlib` at the top of the file
- Create HMAC-SHA256 digest of payload (encoded as UTF-8) with key
- Return digest as 64 lowercase hex characters using `.hexdigest()`

**Function 2: `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
- Build payload by joining claim_id, decision, and expires_at with dots
- Call `sign()` to get signature
- Return `{payload}.{signature}` (four dot-separated parts)

**Function 3: `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
- Handle empty/None tokens: return `("invalid", "", "")`
- Split token by dots; must have exactly 4 parts or return invalid
- Extract and validate each part:
  - claim_id must match pattern `EXP-\d+`
  - decision must be "approve" or "reject"
  - expires_at must be 1-12 digits
  - signature must be exactly 64 hex characters
- If format invalid, return `("invalid", "", "")`
- Compute expected signature using `sign()` on first three parts
- Compare using `hmac.compare_digest()` (never `==`)
- If signature doesn't match, return `("invalid", "", "")`
- Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
- Otherwise return `("ok", claim_id, decision)`

**Function 4: `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
- Execute single UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Check `cursor.rowcount`: 1 means first click (return True), 0 means already decided (return False)
- Do NOT commit (caller manages transaction)

## Tests to Write

No new test files needed. The module uses:
- **`tests/test_module5.py`** (locked, given) - tests all four functions
- Existing tests in earlier modules must continue to pass

## Tests to Run

1. `uv run pytest tests/test_module5.py` - module 5 tests
2. `uv run pytest` - all tests including earlier modules
3. `uv run approvals.py list` - verify claim RC-10 is waiting with links
4. `uv run approvals.py decide "<approve link>"` - test actual decision recording
5. Run same decide command again - verify "already recorded" message
6. `uv run check.py` - all project checks

## What We Will Not Do

- Change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given files)
- Add logging or print statements (key confidentiality)
- Modify token format or add additional validation beyond requirements
- Change database schema or add new tables
- Modify web UI pages or routes
- Add new CLI commands or change existing command behavior
- Create new test files (unless we want extra verification beyond locked tests)

## Implementation Order

1. Add imports (`hmac`, `hashlib`, `re` for pattern matching)
2. Implement `sign()` - foundation for other functions
3. Implement `make_token()` - uses `sign()`
4. Implement `check_token()` - most complex, uses `sign()` for validation
5. Implement `record_decision()` - independent SQL logic
6. Run all tests and verify success criteria
