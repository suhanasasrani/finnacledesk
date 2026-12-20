# Module 5: Code Generation Plan

## Step 1: Implement sign()
- [x] Import `hmac` and `hashlib` at the top of links.py
- [x] Encode the payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as lowercase hex: `.hexdigest()`

## Step 2: Implement make_token()
- [x] Build the payload by joining the three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the token: `f"{payload}.{signature}"`

## Step 3: Implement check_token()
- [x] Handle None or empty strings: strip whitespace and check for empty
- [x] Split the token by dots: `token.split(".")`
- [x] Validate exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Unpack the parts: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id format using regex: `re.match(r'^EXP-\d+$', claim_id)`
- [x] Validate decision is "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits using regex: `re.match(r'^\d{1,12}$', expiry_str)`
- [x] Validate provided_sig is exactly 64 hex characters using regex: `re.match(r'^[0-9a-f]{64}$', provided_sig)`
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Reconstruct the payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Convert expiry_str to int: `expiry = int(expiry_str)`
- [x] Check if expired: `if now >= expiry`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 4: Implement record_decision()
- [x] Execute UPDATE with WHERE clause checking both claim_id and status
- [x] SQL: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Parameters: `(new_status, claim_id)`
- [x] Get the cursor from execute: `cursor = conn.execute(...)`
- [x] Check rowcount: `return cursor.rowcount == 1`
- [x] Do NOT call commit()

## Step 5: Run unit tests
- [x] Run `uv run pytest tests/test_module5.py -v` to verify all 8 tests pass
- [x] Fix any failing tests before continuing

## Step 6: Run integration tests
- [x] Run `uv run approvals.py list` to see waiting claims
- [x] If no claims waiting, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
- [x] Copy an Approve link from the list
- [x] Run `uv run approvals.py decide "<approve_link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"

## Step 7: Run full test suite
- [x] Run `uv run pytest` to verify all tests pass
- [x] Run `uv run check.py` to verify code quality

## Step 8: Write test report
- [x] Document the actual test output with real quotes from each command
- [x] Confirm all success criteria are met
