# Module 5: Requirement Verification Questions

## Question 1: Token expiry timing
When a token's expiry timestamp equals the current time (`now == expires_at`), should the token be considered expired or still valid?

**Options:**
- A. Expired (at or after the expiry means expired) ✓ **Recommended**
- B. Still valid (only strictly after the expiry means expired)
- C. Other (please describe)

**Why recommended:** The module prompt says "at or after the expiry is expired," and the test `test_an_expired_link_is_refused()` explicitly checks that `check_token(make_token(..., NOW, KEY), KEY, NOW)[0] == "expired"`, confirming that equality counts as expired.

[Answer]:

A

## Question 2: Invalid token parts - claim ID format
The docstring says claim IDs "look like EXP-0035". Should `check_token()` validate that the claim_id part matches this exact pattern (uppercase EXP, hyphen, digits)?

**Options:**
- A. Yes, validate the pattern strictly (EXP-\d+) ✓ **Recommended**
- B. No, accept any non-empty string as the claim_id
- C. Other (please describe)

**Why recommended:** The docstring explicitly states "claim IDs look like EXP-0035" as part of the form validation, and the test uses this format consistently.

[Answer]:

A

## Question 3: Invalid token parts - signature length vs content
When checking if the signature is valid hex, should we:

**Options:**
- A. Check both length (exactly 64 characters) AND that all characters are hex digits (0-9a-f) ✓ **Recommended**
- B. Only check the length (64 characters)
- C. Only check that all characters are hex digits (any length)
- D. Other (please describe)

**Why recommended:** The docstring says "the signature is 64 hex characters," meaning both conditions must be true. HMAC-SHA256 always produces exactly 32 bytes = 64 hex characters.

[Answer]:

A

## Question 4: Empty or whitespace tokens
If `check_token()` receives an empty string, None, or only whitespace, what should it return?

**Options:**
- A. ("invalid", "", "") ✓ **Recommended**
- B. Raise an exception
- C. Other (please describe)

**Why recommended:** The function signature returns a tuple for all cases, and the test `test_a_badly_formed_token_is_refused()` includes empty string "" which should return invalid.

[Answer]:

A

## Question 5: record_decision() return value semantics
The function returns `True` if "this click was first". If the claim doesn't exist in the database at all, should it return:

**Options:**
- A. False (no row was updated, so this wasn't first) ✓ **Recommended**
- B. True (there was no prior decision)
- C. Other (please describe)

**Why recommended:** The function's contract is "return True if this click was first" based on the row count from the UPDATE. If the claim doesn't exist, the UPDATE affects 0 rows, so the function returns False. The test `test_a_claim_that_is_not_waiting_is_never_changed()` confirms that a non-matching status returns False.

[Answer]:

A

## Question 6: Signature comparison implementation
The module rules require using `hmac.compare_digest()` instead of `==` for signature comparison. Should this apply:

**Options:**
- A. Only when comparing the full HMAC signatures (the last part of the token) ✓ **Recommended**
- B. Also when comparing other token parts like decision or claim_id
- C. Other (please describe)

**Why recommended:** `hmac.compare_digest()` prevents timing attacks where an attacker measures how long comparison takes to guess the signature byte-by-byte. This only matters for secret values (the signature), not for public values like decision or claim_id. The rule and docstring specifically mention signature comparison.

[Answer]:

A

## Assumptions

1. **Token format is strict**: The token must have exactly 4 parts separated by dots: `claim_id.decision.expiry.signature`. Any other format (fewer or more parts) is invalid.

2. **Decision values**: Only "approve" and "reject" are valid decision values, as shown in the tests and `approvals.py` DECISIONS dict.

3. **Expiry format**: The expiry must be a string of 1-12 digits (as shown in TOKEN_PATTERN regex in approvals.py), representing Unix timestamp in seconds.

4. **Case sensitivity**: The signature must be lowercase hex (as returned by `.hexdigest()`), and comparison is case-sensitive.

5. **Decision status mapping**: The `record_decision()` function receives `new_status` as "approved" or "rejected" (past tense), not "approve"/"reject", because `approvals.py` maps them through the DECISIONS dict before calling.

6. **No validation of claim existence**: `check_token()` only validates the token's form, signature, and expiry. It doesn't check if the claim exists in the database—that's handled by `approvals.py`.

7. **Transaction safety**: `record_decision()` relies on the caller (approvals.py) to manage transactions and handle any database exceptions.
