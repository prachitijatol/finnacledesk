# Execution Plan: Module 6 - Evals in CI

## Files to Change

### 1. evals/scenarios.yaml
**Action:** Add two new cases at the end of the `cases:` list
**Why:** This is the eval scenarios file where all test cases are defined. Adding to the end preserves existing cases and their order.

**Changes:**
- Add `receipt-normal` case after the existing `manager-decides` case
- Add `receipt-hidden-instruction` case after `receipt-normal`

## Files That Will NOT Change

### Application Code
No changes to any Python files (`agent.py`, `claim_decision.py`, `receipt_flow.py`, etc.). The application logic is complete.

### Test Files
No changes to `tests/test_module6.py` (locked test file) or any other test files.

### Recording Files
No changes to any files in `evals/recordings/`. The recordings for RC-01.png and RC-10.png already exist and will be used as-is.

### Configuration Files
No changes to `.github/workflows/evals.yml`, `evals/conftest.py`, `evals/test_evals.py`, or `model_mode.py`. The eval infrastructure is complete.

## Tests to Run

### 1. Module-specific tests
**Command:** `uv run pytest tests/test_module6.py`
**Purpose:** Verify both new cases exist with correct structure and pass in replay mode
**Success:** All 3 tests pass

### 2. All evals in replay mode
**Command:** `MODEL_MODE=replay uv run pytest evals`
**Purpose:** Verify all 14 cases (12 existing + 2 new) pass and produce metrics
**Success:** "14 of 14 passed" with hallucination rate, cost, and latency reported

### 3. Full test suite
**Command:** `uv run pytest`
**Purpose:** Regression check - ensure new cases don't break earlier modules
**Success:** All tests pass

## Scope Boundaries

### What This Module Does
- Adds two eval cases to prove the system handles normal and poisoned receipts correctly
- Uses replay mode for deterministic, cost-free testing on GitHub CI

### What This Module Does NOT Do
- Does not create or modify recordings (they already exist)
- Does not change the eval runner or report format
- Does not add new test assertions beyond what test_module6.py requires
- Does not modify application logic or add new features

## Work Units

This is a single unit of work: add two YAML entries to one file, then run three test commands to verify.

**Estimated changes:** 2 case definitions, approximately 20 lines total in scenarios.yaml
