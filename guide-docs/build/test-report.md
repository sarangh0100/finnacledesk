# Test Report - Module 2: RAG over Finance Handbook

## Unit Tests (tests/test_module2.py)

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ All tests passed

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Sarang\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                             collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 1.95s =========================
```

**Summary:** 6 tests passed, 1 skipped (live test requires RUN_LIVE=1)

## Index Building

**Command:** `uv run build_index.py`

**Result:** ✅ Index built successfully with 12 rules

**Final output:**
```
  - Rules indexed: 12
```

## Integration Test: Meal Limit Question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ Cites FIN-001 correctly

**Reply excerpt:**
```
"Based on FIN-001, your meal limit depends on your grade..."
```

**Citations:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only...",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
]
```

**Verification:** ✅ Citations list contains only FIN-001 (the rule mentioned in the reply)

## Hallucination Prevention Test: Fake Rule FIN-099

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ No citation for FIN-099

**Reply:**
```
"The handbook passages provided do not cover rule FIN-099. Please ask the Finance team."
```

**Citations:** None (key not present in response)

**Confidence:**
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

**Verification:** ✅ Made-up rule FIN-099 does not appear as a source

## System Validation

**Command:** `uv run check.py`

**Result:** ✅ All 8 checks passed

**Output:**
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

All success criteria met:

1. ✅ `uv run pytest tests/test_module2.py` passes (6 passed, 1 skipped)
2. ✅ `uv run build_index.py` ends with "Rules indexed: 12"
3. ✅ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 with only FIN-001 in citations
4. ✅ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. ✅ `uv run check.py` passes every line (8/8 checks)

## Implementation Details

**Three functions implemented:**

1. **`split_into_rules()` in `build_index.py`**: Parses handbook using RULE_ID_PATTERN regex, extracts 12 rules with boundaries correctly calculated to prevent text overlap.

2. **`search()` in `handbook_search.py`**: Embeds question, queries ChromaDB, calculates similarity scores (1 - cosine distance, clamped to [0,1]), returns TOP_K passages best-first.

3. **`found_rule_ids()` in `handbook_search.py`**: Filters Gemini's reply to show only rule IDs that the search actually found, preserving order and removing duplicates.

**Key achievement:** Hallucination prevention works - made-up rule IDs never appear as sources.
