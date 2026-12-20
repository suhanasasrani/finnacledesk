# Code Generation Plan — Module 4

## Steps

- [x] **Step 1:** Write a helper function `_normalize_vendor(vendor: str) -> str` that converts to lowercase, strips leading/trailing spaces, and collapses runs of spaces inside to one space using `re.sub(r"\s+", " ", ...)`.

- [x] **Step 2:** At the start of `decide_claim()`, build the duplicate set: a set comprehension iterating over `earlier_claims`, normalizing each vendor and pairing it with the expense_date: `{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`.

- [x] **Step 3:** Initialize an empty list `checks = []` to collect the three check results.

- [x] **Step 4:** Implement FIN-001 (meal limit check):
  - Get the grade from `claim["grade"]`
  - Look up the limit in `rules["meal_limit"].get(grade)`
  - If the limit is None (grade not found or empty), mark the check as failed
  - Otherwise, compare `claim["amount"] <= limit`
  - Append a check dict to `checks` with rule_id "FIN-001", name "Meal limit for grade", a human-readable `checked` string showing the amount, limit and grade, and the `passed` boolean

- [x] **Step 5:** Implement FIN-003 (deadline check):
  - Parse `claim["expense_date"]` to a date using `date.fromisoformat()`
  - Calculate age as `(today - expense_date).days`
  - Compare `age <= rules["max_age_days"]`
  - Append a check dict to `checks` with rule_id "FIN-003", name "Submitted within deadline", a `checked` string showing the age and limit, and the `passed` boolean

- [x] **Step 6:** Implement FIN-008 (duplicate check):
  - Normalize the claim's vendor with `_normalize_vendor(claim["vendor"])`
  - Check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set
  - Append a check dict to `checks` with rule_id "FIN-008", name "No duplicate claim", a `checked` string saying whether a duplicate was found, and the `passed` boolean (True if NOT a duplicate)

- [x] **Step 7:** Determine the decision and decided_by:
  - If FIN-008 failed (duplicate found): `decision = "refused"`, `decided_by = "FIN-008"`
  - Else if FIN-003 failed (past deadline): `decision = "refused"`, `decided_by = "FIN-003"`
  - Else if FIN-001 failed (over limit or no limit): `decision = "manager_review"`, `decided_by = ""`
  - Else (all three passed): `decision = "approved"`, `decided_by = "AUTO-001"`

- [x] **Step 8:** Return the result dict: `{"decision": decision, "decided_by": decided_by, "checks": checks}`.

- [x] **Step 9:** Remove the `raise NotImplementedError(...)` line.

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass. If any fail, examine the test output, fix the logic, and re-run.

- [x] **Step 11:** Run `uv run pytest` and verify all tests including earlier modules pass.

- [x] **Step 12:** Run the receipt filing integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`, and verify the response is "Approved automatically (AUTO-001)".

- [x] **Step 13:** Run `uv run check.py` and verify every line passes.
