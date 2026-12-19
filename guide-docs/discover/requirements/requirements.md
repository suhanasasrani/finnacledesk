# Requirements — Module 4: Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse or escalate an expense claim using three business rules, in plain Python with no AI, files, database or clock. The function is pure: everything it needs comes in as arguments, making it easy to test and impossible to fool with manipulated text.

## Functional Requirements

### FR1: Check the meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits are in the `rules` dict: grade "1" allows ₹1,500, grade "2" allows ₹2,000, grade "3" allows ₹2,500. A claim exactly at the limit passes. A claim one rupee over goes to manager review. If the employee's grade is empty or not in the limits table, send to manager review (we can't know if it's within a limit we don't have).

**Tested by:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR2: Check the 30-day deadline (FIN-003)
The expense date must be at most `max_age_days` old (30 calendar days). Calculate the age as `(today - expense_date).days` and compare with `<=`. An expense exactly 30 days old passes; 31 days old is refused with `decided_by` "FIN-003". Compare dates as `datetime.date` objects, never as text.

**Tested by:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: Check for duplicates (FIN-008)
Refuse if this employee already has a claim with the same vendor and expense date. Build a set of `(normalized_vendor, date)` pairs once from `earlier_claims`, so each lookup is fast. Normalize vendors by converting to lowercase, trimming leading and trailing spaces, and collapsing runs of spaces inside to one space: `"Cafe  Aroma "` becomes `"cafe aroma"` and matches `"CAFE AROMA"`. A duplicate is refused with `decided_by` "FIN-008". Same vendor on a different date is not a duplicate.

**Tested by:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR4: Run all three checks in order and prioritize refusals
Always run all three checks (FIN-001, FIN-003, FIN-008) and record each in the result, even if one fails. If multiple rules fail, refuse with the highest-priority failure: duplicates (FIN-008) beat deadline (FIN-003). A claim passing all three is approved with `decided_by` "AUTO-001". Anything not clearly fine (over limit, unknown grade) goes to manager review with `decided_by` "".

**Tested by:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`.

### FR5: Return decision, decided_by, and check trail
Return a dict with three keys: `decision` (one of "approved", "refused", "manager_review"), `decided_by` (the rule ID or ""), and `checks` (a list). Each check is a dict with `rule_id`, `name`, `checked` (a human-readable string saying what was compared), and `passed` (boolean). The `checked` field shows the actual values, for example "₹2,501 against the limit of ₹2,500 for grade 3" or "expense date 2026-11-08 is 31 days old (limit: 30)".

**Tested by:** `test_each_check_says_what_was_compared`, and every test examines `decision`, `decided_by` or `checks`.

## Guardrails

**G1: Pure function, no side effects.** `decide_claim()` calls no AI, reads no files, queries no database, checks no clock. Everything it needs is passed in. This makes the logic easy to test and audit, and impossible to manipulate with text on a receipt or in a database.

**G2: Conservative on approval, transparent on refusal.** Anything not clearly passing all three rules goes to manager review or refusal, never to automatic approval. The check trail shows exactly what was compared, so an employee can see why their claim was refused or escalated.

**G3: Efficient duplicate lookup.** Build the set of earlier (vendor, date) pairs once, before checking any claim. Each duplicate check is then a single set lookup, O(1) instead of O(n), however many claims the employee has.

**How code enforces it:**
- The function signature takes arguments only, returns a value, and has no imports that touch the network, filesystem or clock.
- The logic paths: approved only when all three checks pass; refused when FIN-008 or FIN-003 fails; manager review for anything else (over limit, unknown grade, empty vendor or date).
- The duplicate set is built once in a comprehension or loop, then each check uses `in`.

## Success Criteria

The module is complete when:
1. `uv run pytest tests/test_module4.py` passes every test in the locked test file.
2. `uv run pytest` passes every test including earlier modules.
3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, returns "Approved automatically (AUTO-001)".
4. `uv run check.py` passes every line.
