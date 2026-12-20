# Execution Plan — Module 4

## Files to change

**`claim_rules.py`** — Fill in the `decide_claim()` function body (currently raises NotImplementedError). This is the only application file that changes.

## Implementation order

1. **Helper function for vendor normalization** — Write a small function inside `claim_rules.py` that normalizes a vendor string: lowercase, strip, collapse multiple spaces to one. This keeps the duplicate check readable.

2. **Build the duplicate set** — Before checking anything, create a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`. This is built once, making each duplicate lookup O(1).

3. **FIN-001: Meal limit check** — Look up the employee's grade in `rules["meal_limit"]`. If the grade isn't in the dict or is empty, the check fails (send to manager review later). If found, compare `claim["amount"] <= limit`. Record the check with what was compared.

4. **FIN-003: Deadline check** — Parse `claim["expense_date"]` to a `datetime.date`, calculate age as `(today - expense_date).days`, compare with `<= rules["max_age_days"]`. Record the check.

5. **FIN-008: Duplicate check** — Normalize the claim's vendor and check if `(normalized_vendor, claim["expense_date"])` is in the set built in step 2. Record the check.

6. **Decide the outcome** — Apply the priority logic:
   - If FIN-008 failed: refuse with "FIN-008"
   - Else if FIN-003 failed: refuse with "FIN-003"
   - Else if FIN-001 failed or no limit was found: manager review with ""
   - Else: approved with "AUTO-001"

7. **Return the result** — Build and return the dict with `decision`, `decided_by`, and `checks`.

## Tests to run

- `uv run pytest tests/test_module4.py` — All 11 locked tests must pass
- `uv run pytest` — All tests including earlier modules must still pass
- `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — Must return "Approved automatically (AUTO-001)"
- `uv run check.py` — Must pass every line

## What we will not do

- Change any other file (the given files are locked)
- Change `tests/test_module4.py` (it's locked; any extra tests go in a new file)
- Add logging or external calls (the function is pure)
- Optimize prematurely (run all three checks every time, as the requirements state)
