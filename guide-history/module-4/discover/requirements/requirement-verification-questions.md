# Requirement Verification Questions — Module 4

## Question 1: Grade handling for missing or unknown grades
When an employee's grade is empty (`""`) or not found in the meal_limit table, should `decide_claim()` go to manager review, or is there another expected behavior?

**Options:**
- **A. Manager review (recommended)** — Send to manager_review when the grade is empty or not in the limits table, because we can't know if the amount is within a limit.
- B. Refuse the claim — Treat missing grade as a failed check.
- C. Apply a default limit — Use the lowest grade's limit (1500) when grade is unknown.
- D. Other (please describe)

**Reason for recommendation:** The docstring says "anything not clearly fine goes to 'manager_review', never to 'approved'" and specifically mentions "no limit known for the grade" as an example of manager review. The locked test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this.

[Answer]: A

## Question 2: Vendor normalization details
The duplicate check compares vendors "ignoring capitals and extra spaces". Should we also trim leading/trailing spaces, and should multiple spaces inside the name be collapsed to one?

**Options:**
- **A. Yes, trim and collapse (recommended)** — `"Cafe  Aroma "` becomes `"cafe aroma"` for comparison (lowercase, trim outside, collapse inside).
- B. Only lowercase — Keep all spaces as typed.
- C. Trim but don't collapse — Remove leading/trailing only.
- D. Other (please describe)

**Reason for recommendation:** The existing code in `claims_store.py` has a `normalise_vendor()` function that does exactly this: lowercase, strip, and collapse runs of spaces to one. Using the same logic ensures consistency. The locked test shows `"Cafe  Aroma "` matching `"CAFE AROMA"`.

[Answer]: A. Yes, trim and collapse (recommended) A

## Question 3: Date comparison boundary
FIN-003 says "30 days passes, 31 fails". If today is 2026-12-09 and the expense is 2026-11-09, that's exactly 30 days. Should we calculate age as `(today - expense_date).days` and compare with `<=` or `<`?

**Options:**
- **A. Use `<=` with max_age_days (recommended)** — Age of 30 days passes, 31 fails: `(today - expense_date).days <= 30`.
- B. Use `<` with max_age_days + 1 — Same result, different expression.
- C. Use `<` with max_age_days — 30 days would fail.
- D. Other (please describe)

**Reason for recommendation:** The docstring explicitly states "at most max_age_days old passes (30 days passes, 31 fails)". The locked test `test_thirty_days_old_passes` confirms an expense exactly 30 days old should pass.

[Answer]: A. Use `<=` with max_age_days (recommended) A

## Question 4: Check order and early exit
The docstring lists the rules "in this order: FIN-001, FIN-003, FIN-008". Should we run all three checks every time, or stop early when one fails?

**Options:**
- **A. Run all three checks every time (recommended)** — All checks are recorded in the result even if some fail, showing the full picture.
- B. Stop after the first failure — Only record checks up to the first failed one.
- C. Run only until a refusal — Stop at FIN-003 or FIN-008 failure, but check FIN-001 even if it would lead to manager review.
- D. Other (please describe)

**Reason for recommendation:** The return value includes a list of all checks with their pass/fail status. The locked tests like `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` examine `result["checks"][0]`, suggesting all checks are made. The function signature says "checks" (plural) will be returned, implying a complete trail.

[Answer]: A. Run all three checks every time (recommended) A

## Question 5: The `checked` field content
Each check must include `"checked": "<what was compared>"`. What level of detail should this field contain?

**Options:**
- **A. Human-readable comparison detail (recommended)** — For example: "₹2,501 against the limit of ₹2,500 for grade 3", "expense date 2026-11-08 is 31 days old", "vendor 'Cafe Aroma' on 2026-12-07 matches an earlier claim".
- B. Minimal factual statement — For example: "2501 > 2500", "31 > 30", "duplicate found".
- C. Just the values checked — For example: "2501, 2500", "31, 30", "Cafe Aroma, 2026-12-07".
- D. Other (please describe)

**Reason for recommendation:** The locked test `test_each_check_says_what_was_compared` asserts that `check["checked"]` exists and is not empty. The existing code in `claim_decision.py` shows checks with detailed, readable strings like `"₹2,501 against the limit of ₹2,500 for grade 3"`. This helps people understand what was actually compared.

[Answer]: A. Human-readable comparison detail (recommended) A

## Assumptions

I'm making these assumptions based on the given files and locked tests:

1. **Date format:** The `expense_date` in the claim dict is a string in YYYY-MM-DD format, and `today` is a `datetime.date` object. We'll convert the expense_date string to a date object for comparison.

2. **Empty vendor or date:** If a claim somehow has an empty vendor or expense_date, we'll send it to manager review rather than trying to process it (defensive coding).

3. **Earlier claims structure:** Each dict in `earlier_claims` has at least `vendor` and `expense_date` keys, both strings.

4. **No self-match in duplicate check:** The `earlier_claims` list doesn't include the current claim being checked, so we don't need to worry about a claim matching itself.

5. **Result structure:** The function returns exactly three keys: `decision`, `decided_by`, and `checks`. The `checks` list contains dicts with `rule_id`, `name`, `checked`, and `passed` keys.

6. **Refusal priority:** If multiple rules fail, the docstring says "refused with decided_by 'FIN-008' if a duplicate, else 'FIN-003' if past the deadline". This means duplicates take priority over deadline failures.
