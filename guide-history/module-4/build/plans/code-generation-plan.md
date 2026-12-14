# Code Generation Plan: Module 4

## Steps to implement decide_claim()

- [x] **Step 1:** Parse the expense_date string to a datetime.date object using `date.fromisoformat(claim["expense_date"])`

- [x] **Step 2:** Normalize vendor names with a helper: strip, collapse multiple spaces to one, uppercase. Create a set of (normalized_vendor, expense_date) tuples from earlier_claims for duplicate checking.

- [x] **Step 3:** Implement FIN-001 meal limit check - look up grade in rules["meal_limit"], compare amount, create check dict with rule_id, name, checked (plain English), passed (boolean). Handle missing grade as failed.

- [x] **Step 4:** Implement FIN-003 deadline check - calculate (today - expense_date).days, compare to rules["max_age_days"], create check dict. Use <= for the comparison (30 days passes, 31 fails).

- [x] **Step 5:** Implement FIN-008 duplicate check - normalize current claim's vendor, check if (normalized_vendor, expense_date) is in the earlier_claims set, create check dict.

- [x] **Step 6:** Implement decision logic - if FIN-008 failed, refuse with FIN-008. Else if FIN-003 failed, refuse with FIN-003. Else if FIN-001 failed, manager_review with empty string. Else all passed, approve with AUTO-001.

- [x] **Step 7:** Return the result dict with decision, decided_by, and checks list (in order: FIN-001, FIN-003, FIN-008).

- [x] **Step 8:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass.

- [x] **Step 9:** Run `uv run pytest` and verify all tests including earlier modules pass.

- [ ] **Step 10:** Run the end-to-end test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`, verify "Approved automatically (AUTO-001)".

- [ ] **Step 11:** Run `uv run check.py` and verify all checks pass.
