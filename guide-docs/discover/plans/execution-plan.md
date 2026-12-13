# Execution Plan: Module 4

## Files to change

### claim_rules.py
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation. The function signature and docstring stay as given.

**Changes:**
1. Parse the expense_date string to a `datetime.date` object
2. Build a set of (normalized_vendor, date) tuples from earlier_claims for O(1) duplicate lookup
3. Run three checks (FIN-001, FIN-003, FIN-008) in order, each building a check dict
4. Determine the decision and decided_by based on which checks passed
5. Return the result dict with decision, decided_by, and checks list

## Tests to run

### Module 4 tests (new)
`uv run pytest tests/test_module4.py` - all 11 tests must pass:
- Meal limit checks (at limit, over limit, by grade, missing grade)
- Deadline checks (30 days passes, 31 fails)
- Duplicate checks (same vendor+date, different date, duplicate priority)
- Check structure (all three checks present, checked field populated)

### All existing tests
`uv run pytest` - ensures we didn't break earlier modules

### End-to-end flow
`uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - should give "Approved automatically (AUTO-001)" for the ₹1,800 Udupi Corner receipt from 2026-12-08 (1 day old, under E012's grade 3 limit of ₹2,500, no duplicate)

### Code quality
`uv run check.py` - all checks must pass

## What we will NOT do

- Not changing any other files (claim_decision.py, receipt_reader.py, etc. are given and work)
- Not adding helper functions or classes outside decide_claim() - keep it simple and contained
- Not changing test_module4.py (it's locked)
- Not adding configuration files or external data sources
- Not optimizing beyond the required set-based duplicate check (premature optimization would add complexity)

## Order of work

1. Implement the three rule checks with proper normalization and date handling
2. Implement the decision logic with correct priority (duplicate > deadline > meal limit)
3. Run test_module4.py and fix any failures
4. Run the full test suite
5. Run the end-to-end flow test
6. Run check.py
7. Verify no test output or file contains API keys
