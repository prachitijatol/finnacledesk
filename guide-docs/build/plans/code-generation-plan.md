# Module 5: Code Generation Plan

## Checklist

### Step 1: Add Required Imports
- [x] Add `import hmac` at top of `links.py`
- [x] Add `import hashlib` at top of `links.py`
- [x] Add `import re` at top of `links.py` for pattern matching in validation

### Step 2: Implement `sign()` Function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode payload as UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC-SHA256: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return hex digest in lowercase: `.hexdigest()`
- [x] Verify return type is `str` with 64 characters

### Step 3: Implement `make_token()` Function
- [x] Remove the `raise NotImplementedError` line
- [x] Build payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get signature
- [x] Return full token: `f"{payload}.{signature}"`
- [x] Verify token format is `claim_id.decision.expires_at.signature` (4 parts)

### Step 4: Implement `check_token()` Function - Format Validation
- [x] Remove the `raise NotImplementedError` line
- [x] Handle empty/None: `if not token or not token.strip():` return `("invalid", "", "")`
- [x] Strip whitespace: `token = token.strip()`
- [x] Split by dots: `parts = token.split(".")`
- [x] Check exactly 4 parts: `if len(parts) != 4:` return `("invalid", "", "")`
- [x] Extract parts: `claim_id, decision, expires_str, signature = parts`

### Step 5: Implement `check_token()` Function - Part Validation
- [x] Validate claim_id pattern: `if not re.match(r'^EXP-\d+$', claim_id):` return invalid
- [x] Validate decision: `if decision not in ('approve', 'reject'):` return invalid
- [x] Validate expiry format: `if not re.match(r'^\d{1,12}$', expires_str):` return invalid
- [x] Validate signature format: `if not re.match(r'^[0-9a-f]{64}$', signature):` return invalid
- [x] Convert expiry to int: `expires_at = int(expires_str)`

### Step 6: Implement `check_token()` Function - Signature Check
- [x] Build payload from first 3 parts: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute expected signature: `expected = sign(payload, key)`
- [x] Compare using constant-time: `if not hmac.compare_digest(signature, expected):` return invalid
- [x] Note: Never use `==` for signature comparison (timing attack protection)

### Step 7: Implement `check_token()` Function - Expiry Check
- [x] Check if expired: `if now >= expires_at:` return `("expired", claim_id, decision)`
- [x] If all checks pass: return `("ok", claim_id, decision)`

### Step 8: Implement `record_decision()` Function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute UPDATE with WHERE clause: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get row count: `affected = cursor.rowcount`
- [x] Return True if first click: `return affected == 1`
- [x] Verify no `conn.commit()` call (caller manages transaction)

### Step 9: Verify Implementation
- [x] Read the completed `links.py` to verify all functions implemented
- [x] Check that all `NotImplementedError` exceptions are removed
- [x] Verify `hmac.compare_digest()` is used (not `==`)
- [x] Verify `record_decision()` has no commit call
- [x] Verify imports are present at top of file

### Step 10: Run Tests
- [x] Run `uv run pytest tests/test_module5.py` - must pass all tests
- [x] Run `uv run pytest` - must pass all tests including earlier modules
- [x] Run `uv run check.py` - must pass all checks

### Step 11: Test CLI Commands
- [x] Run `uv run approvals.py list` - verify claim with links appears
- [x] Copy an Approve link from output
- [x] Run `uv run approvals.py decide "<approve link>"` - verify "Decision recorded: approved"
- [x] Run same command again - verify "Decision already recorded"

### Step 12: Create Test Report
- [x] Document all test results with real output quoted
- [x] Verify all success criteria are met
- [x] Check against module checklist
