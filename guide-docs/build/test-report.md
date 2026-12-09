# Test Report - Module 2: RAG over the handbook

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** All tests passed (6 passed, 1 skipped)

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\prach\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                             collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 3.30s =========================
```

**Explanation:** All six non-live tests pass. The live test is skipped (as expected without RUN_LIVE=1 environment variable). Tests verified:
- Handbook splits into 12 rules
- Each rule has correct id, title, and text boundaries
- Search returns closest passages first
- Passages have all required fields with scores in [0, 1]
- Only rule IDs found by search are kept
- Made-up rule IDs are filtered out

---

## Index Build

**Command:** `uv run build_index.py`

**Result:** Success - "Rules indexed: 12"

```
2026-12-09 16:49:13,319 - __main__ - INFO -   - Rules indexed: 12
```

**Explanation:** The handbook was downloaded, cleaned, split into 12 rules, embedded with Gemini, and stored in ChromaDB. Each rule is now searchable by semantic similarity.

---

## End-to-End Test: Valid Rule Citation

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** Reply cites FIN-001, citations list contains only FIN-001

```json
{
  "reply": "Based on the FinWorks handbook, your meal limit (the whole bill) depends on your grade as set out in HR-017:\n\n* Grade 1: ₹1,500 (FIN-001)\n* Grade 2: ₹2,000 (FIN-001)\n* Grade 3: ₹2,500 (FIN-001)",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Explanation:** The search found FIN-001 as the most relevant passage (score 0.71). The reply cites FIN-001 three times, and only FIN-001 appears in the citations list. Confidence is "verified" because the top passage scores ≥ 0.7.

---

## End-to-End Test: Hallucination Prevention

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** No citation for FIN-099 (made-up rule ID)

```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Explanation:** The search found other rules (best match: 0.75), but FIN-099 doesn't exist in the handbook. The reply correctly says the rule is not covered, and no citations are shown. Confidence is "unsure" with a note that no rule was cited. This prevents showing made-up rules as sources.

---

## Code Quality Checks

**Command:** `uv run check.py`

**Result:** All 8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Explanation:** All system checks pass:
- Environment variables configured
- Web routes working (/, /api/employees, /api/chat)
- Gemini API responding
- LangSmith tracing configured
- Handler returns proper structure
- Handbook index exists and is queryable

---

## Summary

✓ **All requirements met:**
1. Handbook splits into 12 rules with correct boundaries
2. Search finds relevant passages by semantic similarity with scores [0, 1]
3. Citations show only rule IDs the search actually found
4. Made-up rule IDs like FIN-099 are never shown as sources
5. All code passes quality checks
