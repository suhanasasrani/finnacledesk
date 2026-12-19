# Test Report — Module 4

## Implementation Summary

Implemented `decide_claim()` in `claim_rules.py` with:
- A helper function `_normalize_vendor()` to normalize vendor names (lowercase, trim, collapse spaces)
- A duplicate set built once from `earlier_claims` for O(1) duplicate lookups
- Three business rule checks (FIN-001, FIN-003, FIN-008) run in order
- Priority logic: duplicates beat deadline, both beat meal limit
- Human-readable check trail showing what was compared

## Test Results

### Module 4 tests
Command: `uv run pytest tests/test_module4.py -v`

Output:
```
============ 11 passed in 0.11s ============
```

All 11 locked tests passed.

### All tests
Command: `uv run pytest`

Output:
```
43 passed in 37.11s
```

All tests including earlier modules still pass.

### Integration test
Command: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`

Output (second command):
```
"**Approved automatically (AUTO-001).** Claim EXP-0034 is filed: UDUPI CORNER, 2026-12-08, ₹1,800."
```

The claim was approved automatically as expected. The check trail shows:
- FIN-001: passed (₹1,800 against ₹2,500 limit for grade 3)
- FIN-003: passed (1 day old, limit 30)
- FIN-008: passed (not a duplicate)
- AUTO-001 checks: all passed

### Code quality checks
Command: `uv run check.py`

Output:
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All quality checks passed.

## What Works

1. **Pure function**: No AI, no files, no database inside `decide_claim()`. Everything comes in as arguments.

2. **Efficient duplicate checking**: The set of (normalized_vendor, date) pairs is built once, then each duplicate check is a single O(1) lookup.

3. **Date comparison as dates**: Expense dates are parsed with `date.fromisoformat()` and age is calculated as `(today - expense_date).days`, not text comparison.

4. **Conservative approval logic**: Anything not clearly passing all three rules (over limit, unknown grade, duplicate, late) goes to manager review or refusal, never to automatic approval.

5. **Complete check trail**: All three checks are always run and recorded with human-readable `checked` strings, so employees can see exactly what was compared.

6. **Correct priority**: Duplicates (FIN-008) take priority over deadline failures (FIN-003), and both are refusals while meal limit failures go to manager review.
