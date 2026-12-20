# Module 5: Requirements

## Goal
Enable managers to approve or reject expense claims through secure, signed links that cannot be forged and ensure only the first decision is recorded, even if multiple clicks happen simultaneously.

## Functional Requirements

### FR1: Generate cryptographically signed tokens
The system must create approval tokens in the format `claim_id.decision.expiry.signature` where:
- `claim_id` matches the pattern EXP-\d+ (e.g., EXP-0035)
- `decision` is either "approve" or "reject"
- `expiry` is a Unix timestamp (1-12 digits)
- `signature` is HMAC-SHA256 of the first three parts, as 64 lowercase hexadecimal characters

**How tested:** `test_a_good_link_works()` creates a token and verifies its format and structure.

### FR2: Detect forged or altered tokens
The system must mark a token as "invalid" if:
- The token doesn't have exactly 4 dot-separated parts
- The claim_id doesn't match EXP-\d+
- The decision is not "approve" or "reject"
- The expiry is not 1-12 digits
- The signature is not exactly 64 hexadecimal characters
- The signature doesn't match the HMAC-SHA256 of the first three parts

**How tested:** `test_a_changed_letter_is_refused()` changes one character in various parts of a valid token and verifies all are rejected. `test_a_link_signed_with_another_key_is_refused()` and `test_a_badly_formed_token_is_refused()` verify signature and format validation.

### FR3: Reject expired tokens
The system must mark a token as "expired" (not "invalid") when the current time is at or after the expiry timestamp.

**How tested:** `test_an_expired_link_is_refused()` creates tokens with expiry in the past and at the current moment, verifying both return "expired" with the correct claim_id and decision.

### FR4: Record manager decision exactly once
The system must update a claim's status to the manager's decision only if the claim's current status is "manager_review". If two decisions for the same claim arrive simultaneously, only the first one changes the database; the second returns False and changes nothing.

**How tested:** `test_the_first_click_records_the_decision()` verifies a decision is recorded. `test_a_second_click_changes_nothing()` verifies a second decision (even a different one) is ignored. `test_a_claim_that_is_not_waiting_is_never_changed()` verifies claims with other statuses are never altered.

## Guardrails

### G1: Timing attack protection
**What must never happen:** An attacker must not be able to forge a signature by measuring how long signature comparison takes.

**How enforced:** Use `hmac.compare_digest()` instead of `==` when comparing signatures. This function takes constant time regardless of how many characters match, preventing attackers from learning the signature byte-by-byte through timing measurements.

**How tested:** Code inspection during review; `test_a_changed_letter_is_refused()` verifies all signature mismatches are caught.

### G2: Race condition protection
**What must never happen:** Two simultaneous clicks on approval links must not both record decisions or create an inconsistent state.

**How enforced:** Use a single atomic SQL UPDATE with a WHERE clause that includes `status = 'manager_review'`. The database's row-level locking ensures only one UPDATE succeeds; the rowcount reveals which click won. No separate read-then-write that could allow both clicks to pass the check.

**How tested:** `test_a_second_click_changes_nothing()` verifies the second click fails and doesn't change the recorded decision.

### G3: Transaction safety
**What must never happen:** A partially-committed decision must not leave the database in an inconsistent state.

**How enforced:** `record_decision()` does not commit; it only executes the UPDATE. The caller (`approvals.py`) manages the transaction and can rollback if any part fails.

**How tested:** Code inspection during review; the function signature and docstring specify no commit happens.

## Test Coverage Summary

All requirements are tested by the locked test file `tests/test_module5.py`:
- Signature generation and verification (FR1, FR2, G1)
- Format validation for all token parts (FR2)
- Expiry checking at boundary conditions (FR3)
- First-click-wins with concurrent decisions (FR4, G2)
- Status-guarded updates (FR4)

Integration testing through `approvals.py` commands verifies the functions work correctly with the full system.
