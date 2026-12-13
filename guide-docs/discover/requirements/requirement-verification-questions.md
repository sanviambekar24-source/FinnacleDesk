# Requirements Verification Questions: Module 4

## Question 1: Duplicate detection scope
When checking for duplicates (FIN-008), should we compare:
- **A. Only vendor and date** (recommended: matches the docstring and test; each check is then O(1) with a set lookup)
- B. Vendor, date, and amount
- C. All claim fields
- D. Other (please describe)

**Why A is recommended:** The docstring specifies "same vendor and date", and the test `test_a_duplicate_wins_over_the_deadline` confirms that two claims with identical vendor and date but different amounts (one late) would both be duplicates. Using a set of (vendor, date) pairs gives us constant-time lookup.

[Answer]: A

---

## Question 2: Vendor normalization details
When normalizing vendor names for duplicate comparison, should we:
- **A. Strip all leading/trailing spaces, collapse internal spaces to single spaces, convert to uppercase** (recommended: handles "Cafe  Aroma " vs "CAFE AROMA" as shown in the test)
- B. Only strip leading/trailing spaces and convert to lowercase
- C. Remove all spaces entirely and convert to uppercase
- D. Other (please describe)

**Why A is recommended:** The test shows `"Cafe  Aroma "` (with trailing space and double internal space) must match `"CAFE AROMA"`. This requires removing extra internal spaces, not just trimming edges.

[Answer]: A

---

## Question 3: Grade not found behavior
When an employee's grade is empty string or not in the meal_limit dictionary:
- **A. Send to manager_review with FIN-001 check marked as failed** (recommended: "anything not clearly fine goes to manager review")
- B. Send to manager_review without running FIN-001
- C. Refuse the claim
- D. Other (please describe)

**Why A is recommended:** The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms manager_review is the outcome. Including a failed FIN-001 check documents why the automatic decision couldn't be made.

[Answer]: A

---

## Question 4: Checks array structure when multiple rules fail
If both FIN-001 and FIN-003 fail, should the checks array:
- **A. Include all three checks (FIN-001, FIN-003, FIN-008), each marked passed/failed** (recommended: gives complete audit trail)
- B. Stop at the first failure
- C. Only include the checks that failed
- D. Other (please describe)

**Why A is recommended:** The test `test_a_claim_that_passes_all_three_rules_is_approved` expects exactly three checks in order. Running all checks even when one fails gives the manager complete information.

[Answer]: A

---

## Question 5: "checked" field content
The "checked" field in each check result should contain:
- **A. A plain English sentence stating what was compared, e.g., "₹2,600 against the grade 3 limit of ₹2,500"** (recommended: readable by managers reviewing the decision)
- B. JSON data with the values
- C. Just the numeric values
- D. Other (please describe)

**Why A is recommended:** The test `test_each_check_says_what_was_compared` verifies that `check["checked"]` exists and is truthy. Plain language matches the existing pattern in `claim_decision.py` where AUTO-001 checks use readable sentences.

[Answer]: A

---

## Question 6: Date comparison edge case
For the 30-day deadline (FIN-003), if today is 2026-12-09 and the expense date is 2026-11-09:
- **A. This is exactly 30 days old and should PASS** (recommended: matches test `test_thirty_days_old_passes`)
- B. This is 31 days old and should FAIL
- C. Use business days instead of calendar days
- D. Other (please describe)

**Why A is recommended:** The test explicitly checks that a claim from 2026-11-09 evaluated on 2026-12-09 passes, while 2026-11-08 fails. This is (today - expense_date).days <= 30, where 30 passes and 31 fails.

[Answer]: A

---

## Assumptions

Based on the docstring, tests, and given files, I'm assuming:

1. **Decision priority:** FIN-008 (duplicate) takes precedence over FIN-003 (deadline) when both fail, as shown in `test_a_duplicate_wins_over_the_deadline`. FIN-001 doesn't cause refusal, only manager review.

2. **Date format:** The expense_date in the claim dict arrives as a string in "YYYY-MM-DD" format and must be parsed to datetime.date for comparison.

3. **Amount format:** The amount arrives as a number (int or float), not as a string.

4. **Return structure:** The result dict must have exactly these keys: "decision", "decided_by", and "checks" (a list).

5. **Empty earlier_claims:** An empty list for earlier_claims is valid and means no duplicates exist.

6. **Pure function:** No imports beyond datetime are needed; everything operates on the provided arguments.

Please confirm these assumptions are correct, or let me know what needs adjustment.
