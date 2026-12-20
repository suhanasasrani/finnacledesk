# Module 5: Execution Plan

## Files to change

### 1. `links.py`
Fill in the four functions in order:

**`sign(payload: str, key: bytes) -> str`**
- Compute HMAC-SHA256 of the payload (UTF-8 encoded) using the key
- Return the digest as 64 lowercase hexadecimal characters
- Uses: `hmac.new()`, `.hexdigest()`

**`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
- Build the payload by joining claim_id, decision, and expires_at with dots
- Call `sign()` to get the signature
- Return the payload with the signature appended: `payload.signature`

**`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
- Validate token format: exactly 4 dot-separated parts
- Validate each part: claim_id matches EXP-\d+, decision is approve/reject, expiry is 1-12 digits, signature is 64 hex chars
- Recompute the signature for the first three parts using `sign()`
- Compare signatures with `hmac.compare_digest()` (not `==`)
- Check expiry: if `now >= expiry`, return ("expired", claim_id, decision)
- Return ("ok", claim_id, decision) if all checks pass, or ("invalid", "", "") if any check fails

**`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
- Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Check the cursor's rowcount: 1 means first click (return True), 0 means already decided (return False)
- Do not commit (the caller manages the transaction)

## Tests to run

### Unit tests (locked)
- `uv run pytest tests/test_module5.py` - must pass all 8 tests

### Integration tests
- `uv run approvals.py list` - shows waiting claims with Approve and Reject links
- `uv run approvals.py decide "<approve_link>"` - records the decision
- Running the same command again - prints "Decision already recorded"

### Full test suite
- `uv run pytest` - all earlier modules' tests still pass
- `uv run check.py` - all code quality checks pass

## What we will NOT do

- We will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (they are given and locked)
- We will not add web server code or modify routes (approval_pages.py already has them)
- We will not create or manage the secret key file (approvals.py handles that)
- We will not add transaction management or commit logic (approvals.py owns the transaction)
- We will not validate that claims exist in the database inside `check_token()` (approvals.py does that after the token is validated)
- We will not add logging or print statements in the four functions
- We will not handle exceptions beyond what Python raises naturally (like sqlite3 errors)

## Implementation order

1. Implement `sign()` - the foundation for the signature system
2. Implement `make_token()` - builds on `sign()`
3. Implement `check_token()` - uses `sign()` to verify tokens
4. Implement `record_decision()` - independent database operation
5. Run unit tests to verify each function
6. Run integration tests to verify the system works end-to-end
