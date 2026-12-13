# Test Report: Module 2

## Test 1: Unit tests
**Command:** `uv run pytest tests/test_module2.py`

**Result:** PASS
```
======================== 6 passed, 1 skipped in 4.13s =========================
```

All unit tests passed. The live test was skipped as expected (requires RUN_LIVE=1).

## Test 2: Build index
**Command:** `uv run build_index.py`

**Result:** PASS
```
  - Rules indexed: 12
```

The handbook was downloaded, cleaned, split into 12 rules, embedded, and stored in ChromaDB.

## Test 3: Meal limit question (should cite FIN-001)
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** PASS
```json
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
```

FIN-001 is correctly cited as the only source. The reply also mentions HR-017, but that's not a Finance rule so it's not in the citations (which is correct behavior).

## Test 4: Non-existent rule question (should not cite FIN-099)
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** PASS
```json
{
  "reply": "The handbook passages provided do not contain any information about rule FIN-099. If you have questions regarding this, please ask the Finance team.",
  ...
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

No citations field appears, meaning FIN-099 was correctly filtered out. Gemini correctly said it couldn't find the rule.

## Test 5: Code quality checks
**Command:** `uv run check.py`

**Result:** PASS
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All environment checks, API tests, and integration tests passed.

## Summary

All five success criteria are met:
1. ✓ Unit tests pass (6 passed, 1 skipped)
2. ✓ Index builds with 12 rules
3. ✓ Meal question cites FIN-001
4. ✓ FIN-099 question shows no citation for the made-up rule
5. ✓ All code quality checks pass

The three functions work correctly:
- `split_into_rules()`: Parses 12 rules with clean boundaries
- `search()`: Returns 5 passages with scores between 0 and 1, best-first
- `found_rule_ids()`: Filters out hallucinated rule IDs like FIN-099
