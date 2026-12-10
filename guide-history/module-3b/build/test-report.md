# Module 3b: Test Report

## Unit tests: pytest

**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:** All 12 tests passed

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\prach\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 12 items

tests\test_module3b.py ............                                      [100%]
============================= 12 passed in 32.12s =========================== ==
```

**Tests covered:**
- Guard refuses other employee IDs (E012, e012, E013)
- Guard allows asker's own ID or no ID
- Refused message makes no AI call and no tool call
- Agent calls tool then answers
- Steps are in chronological order (ai, tool, ai)
- Tokens are summed correctly
- Agent stops after 4 AI calls
- Two messages in a row through the chat page

## End-to-end tests: ask.py

### Test 1: Meal limit question cites FIN-001

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ PASS - Cited FIN-001 (Meals)

```json
{
  "reply": "According to FinWorks Finance Policy (**FIN-001**), meal limits depend on your grade:\n\n* **Grade 1:** ₹1,500\n* **Grade 2:** ₹2,000\n* **Grade 3:** ₹2,500\n\nYour grade is set out in HR-017.",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

### Test 2: Claims status mentions EXP-0033 only

**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✓ PASS - Mentioned EXP-0033 (Karan's claim), no other employee's claims

```json
{
  "reply": "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) is currently **pending**.",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini (AI call 1)", "seconds": 0.65, "tokens": 517},
    {"kind": "tool", "title": "Called get_my_expense_claims", "detail": "1 result", "seconds": 0.01},
    {"kind": "ai", "title": "Asked Gemini (AI call 2)", "seconds": 0.65, "tokens": 663}
  ],
  "usage": {
    "ai_calls": 2,
    "total_tokens": 1180
  }
}
```

### Test 3: Other employee's claims refused with no AI/tool calls

**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** ✓ PASS - Refused before any AI call

```json
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Access denied",
      "detail": "You can only view your own expense claims."
    }
  ],
  "refusal": {
    "title": "Access denied",
    "reason": "You can only view your own expense claims."
  }
}
```

**Log output confirms:** `Refused before any AI call: Access denied`

## System validation: check.py

**Command:** `uv run check.py`

**Result:** ✓ All 8 checks passed

```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

## Summary

All requirements met:
- ✓ Guard refuses other employee IDs before any AI call
- ✓ Guard allows asker's own ID or no ID
- ✓ Agent loop with model step, tool step, and routing edge
- ✓ Agent stops after 4 AI calls max
- ✓ Steps in chronological order
- ✓ Token counts summed correctly
- ✓ Integration with chat page works

The two guardrails are enforced in code:
- **GR1:** Guard regex in Python (not prompt) blocks other employee IDs
- **GR2:** Routing edge condition (`ai_calls < 4`) prevents runaway loops

No issues found.
