# Requirements: Module 5 - Signed Links and "First Click Wins"

## Goal
Implement four functions in `links.py` that enable secure, single-use approval links for FinnacleDesk. Each link carries an HMAC-SHA256 signature that prevents forgery, and decisions are recorded exactly once even under concurrent access.

## Functional Requirements

### FR1: Sign a payload with HMAC-SHA256
`sign(payload: str, key: bytes) -> str` produces the HMAC-SHA256 signature of the payload using the secret key, returned as 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the signature matches the expected hash, differs for different payloads and keys, and contains only hex characters.

### FR2: Build a signed token
`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str` constructs a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**Test:** `test_a_good_link_works` verifies the token has the correct form with four dot-separated parts starting with the claim ID and decision.

### FR3: Validate token form, signature, and expiry
`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]` returns `(outcome, claim_id, decision)` where outcome is:
- `"invalid"` if the token has the wrong form (claim ID not matching EXP-NNNN, decision not "approve" or "reject", expiry not digits, signature not 64 hex chars) or the signature doesn't match
- `"expired"` if `now >= expires_at`
- `"ok"` if the token is valid and not expired

For "invalid" tokens, return empty strings for claim_id and decision. For "expired" tokens, return the parsed claim_id and decision.

**Tests:**
- `test_a_changed_letter_is_refused`: any alteration to any part returns "invalid"
- `test_a_link_signed_with_another_key_is_refused`: wrong key returns "invalid"
- `test_a_badly_formed_token_is_refused`: malformed tokens return "invalid"
- `test_an_expired_link_is_refused`: tokens at or after expiry return "expired"

### FR4: Record decision atomically with "first click wins"
`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool` updates the claim's status to `new_status` and sets `decided_by` to `'manager'` only if the claim's current status is `'manager_review'`. Returns True if this was the first click (one row updated), False if the claim was already decided or doesn't exist (zero rows updated). Does not commit.

**Tests:**
- `test_the_first_click_records_the_decision`: first call returns True and updates the row
- `test_a_second_click_changes_nothing`: second call returns False, status unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed`: claims with other statuses are never changed

## Guardrails

### G1: Timing-safe signature comparison
Signatures must be compared using `hmac.compare_digest()`, never with `==`. This prevents timing attacks where an attacker measures how long comparison takes to guess each byte of a valid signature.

**Enforcement:** Use `hmac.compare_digest(computed_signature, provided_signature)` in `check_token()`.

**Test:** Code review during implementation; no direct test, but the requirement is explicit in the module rules.

### G2: Atomic "first click wins" with no race condition
Two simultaneous clicks must not both succeed. The decision is recorded with one SQL UPDATE whose WHERE clause checks `status = 'manager_review'`, so only the first UPDATE finds a matching row.

**Enforcement:** Use `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` and check `cursor.rowcount`.

**Test:** `test_a_second_click_changes_nothing` verifies two sequential calls; concurrent access is assumed handled by SQLite's transaction isolation.

### G3: Never leak the secret key
The key is loaded by `approvals.py` from `data/approval.key` and passed to these functions. The functions must never print, log, or commit the key to version control.

**Enforcement:** `links.py` receives the key as a parameter and uses it only for HMAC operations. `data/approval.key` is already in `.gitignore`.

**Test:** Manual inspection at Finish stage using `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to ensure no keys in staged files.

### G4: Transaction ownership
`record_decision()` must not call `commit()` or `rollback()` because `approvals.py` manages the transaction, allowing it to update both the claims table and the approval_requests table atomically.

**Enforcement:** `record_decision()` only executes the UPDATE and returns; no transaction control statements.

**Test:** Code review; `test_a_second_click_changes_nothing` implicitly verifies the function works within a transaction context.

## Summary
Four functions implement secure approval links: `sign()` and `make_token()` create HMAC-SHA256 signatures, `check_token()` validates them with timing-safe comparison, and `record_decision()` enforces "first click wins" with an atomic SQL UPDATE. These guarantees prevent forgery, timing attacks, and race conditions.
