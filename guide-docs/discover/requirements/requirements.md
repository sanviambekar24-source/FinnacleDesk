# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims using three business rules executed in plain Python. The function must be pure (no AI calls, no file access, no database, no system clock) so it can be tested reliably and cannot be fooled by manipulated receipt text.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Limits from the rules dict: grade 1 → ₹1,500, grade 2 → ₹2,000, grade 3 → ₹2,500. If the grade is empty or has no limit in the rules dict, the check fails and the claim goes to manager review.

**Test:** Amount ≤ limit passes. Amount > limit fails. Missing grade fails.

### FR2: Check 30-day deadline (FIN-003)
The expense date must be at most 30 calendar days old. Calculate age as `(today - expense_date).days`. An age of 30 days passes; 31 days fails. Compare dates as `datetime.date` objects, never as strings.

**Test:** Expense date exactly 30 days ago passes. 31 days ago fails.

### FR3: Check for duplicates (FIN-008)
Refuse the claim if an earlier claim from the same employee has the same vendor and expense date. Normalize vendor names by converting to uppercase and collapsing multiple spaces to single spaces (so "Cafe  Aroma " matches "CAFE AROMA"). Build a set of (normalized_vendor, date) pairs from `earlier_claims` once, then check the current claim's pair against that set for O(1) lookup.

**Test:** Same vendor and date is a duplicate. Same vendor on a different date is not.

### FR4: Run all three checks in order and return complete results
Execute FIN-001, FIN-003, and FIN-008 in that order. All three checks run even if one fails, to provide a complete audit trail. Each check returns: rule_id, name (short description), checked (plain English sentence of what was compared), and passed (boolean).

**Test:** The checks list contains exactly three items, one for each rule.

### FR5: Decide based on check results
- **Refused** with decided_by "FIN-008" if duplicate check fails (even if deadline also fails; duplicates take priority)
- **Refused** with decided_by "FIN-003" if deadline check fails and duplicate check passes
- **Approved** with decided_by "AUTO-001" only if all three checks pass
- **Manager review** with decided_by "" (empty string) if the meal limit check fails (over limit or no known grade)

The rule is: anything not clearly fine goes to a manager, never to automatic approval.

**Test:** Duplicate → refused (FIN-008). Late → refused (FIN-003). Over limit → manager_review. All pass → approved (AUTO-001).

## Guardrails (what must never happen)

### G1: Never approve a claim that fails any rule
If FIN-001, FIN-003, or FIN-008 fails, the decision must be "refused" or "manager_review", never "approved". The code enforces this by checking all three results before setting decision to "approved".

**How enforced:** The decision logic only sets "approved" when `all(check["passed"] for check in checks)` is true for FIN-001, FIN-003, and FIN-008.

### G2: Never trust external data inside decide_claim
The function is pure: no calls to AI models, no file reads, no database queries, no system clock. This prevents an attacker from manipulating the decision by injecting instructions into receipt text, config files, or the database.

**How enforced:** `decide_claim()` takes only four arguments (claim dict, rules dict, earlier_claims list, today date). All data comes from the caller. No imports except `datetime`.

### G3: Never allow duplicate claims
A duplicate claim (same vendor and date as an earlier claim) must always be refused with decided_by "FIN-008", even if other rules would also fail.

**How enforced:** Duplicate check runs last in the sequence, and the decision logic gives FIN-008 priority over FIN-003 when both fail.

### G4: Never compare dates as strings
Date arithmetic on strings (e.g., "2026-12-09" vs "2026-11-09") gives wrong results. All date comparisons use `datetime.date` objects.

**How enforced:** Parse claim["expense_date"] to `datetime.date` using `datetime.date.fromisoformat()`. The `today` argument is already a date object.

## How each requirement will be tested

- **FR1 (meal limit):** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`
- **FR2 (deadline):** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`
- **FR3 (duplicates):** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`
- **FR4 (all checks run):** `test_a_claim_that_passes_all_three_rules_is_approved` (checks length is 3), `test_each_check_says_what_was_compared`
- **FR5 (decision logic):** All tests above, plus `test_a_duplicate_wins_over_the_deadline`
- **Guardrails:** Enforced by FR1-FR5 passing; additionally verified by running the full claim flow with `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` to confirm end-to-end approval.
