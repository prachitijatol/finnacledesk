# Module 5: Requirements

## Goal

Implement secure approval links for manager decisions with two guarantees: links cannot be forged or tampered with (signature integrity), and only the first click on any link records a decision (atomic first-click-wins).

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string using the key bytes, returning exactly 64 lowercase hexadecimal characters.

**How tested:** Unit test verifies known input produces expected signature, different inputs/keys produce different signatures, and output contains only hex characters.

### FR2: Token Assembly
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature` where signature is the HMAC-SHA256 of the first three parts joined by dots.

**How tested:** Unit test verifies token has correct format (4 dot-separated parts starting with claim ID and decision), and that checking the token returns "ok".

### FR3: Token Validation
`check_token(token, key, now)` validates token form, signature, and expiry. Returns a tuple `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

**Invalid if:** wrong format (not 4 parts; claim ID not EXP-\d+; decision not approve/reject; expiry not 1-12 digits; signature not 64 hex chars) OR signature doesn't match.

**Expired if:** valid token but `now >= expires_at`.

**How tested:** Unit tests verify good tokens return "ok", any character change returns "invalid", wrong key returns "invalid", badly-formed tokens return "invalid", and tokens with `now >= expiry` return "expired" with correct claim_id and decision.

### FR4: Atomic Decision Recording
`record_decision(conn, claim_id, new_status)` records the manager's decision only if the claim is still in `manager_review` status. Returns `True` if this call recorded the decision (was first), `False` if decision already recorded (was second or later).

**How tested:** Unit tests verify first call returns True and updates status to new_status and decided_by to 'manager', second call returns False and changes nothing, and calls on claims not in manager_review status return False and change nothing.

## Guardrails

### G1: Timing Attack Protection
Signature comparison uses `hmac.compare_digest()` instead of `==`. This takes constant time regardless of how many characters match, preventing attackers from learning valid signature prefixes through timing measurements.

**Enforced by:** Using `hmac.compare_digest()` for all signature comparisons in `check_token()`. Never using `==` or other equality checks on signatures.

### G2: Race Condition Protection
Decision recording uses one SQL UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. The row count determines if this was first. No separate read-then-write that could allow two simultaneous clicks to both succeed.

**Enforced by:** Single `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` statement. The `cursor.rowcount` tells us if we modified a row (first click) or not (already decided).

### G3: Transaction Boundary Respect
`record_decision()` doesn't commit. The caller (`approvals.py`) manages the transaction, allowing it to atomically update both the claims table and the approval_requests table.

**Enforced by:** No `conn.commit()` call in `record_decision()`. The function only executes UPDATE and returns the result.

### G4: Key Confidentiality
The secret key never appears in logs, print statements, or committed code. It stays in `data/approval.key` which is gitignored.

**Enforced by:** No logging or printing of the key parameter. The key is only used for HMAC operations and never exposed. File `data/approval.key` is already in `.gitignore`.

## Scope

**In scope:** Four functions in `links.py` only.

**Out of scope:** Changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given files). Web UI or database schema changes. Additional security features beyond signature and first-click-wins.
