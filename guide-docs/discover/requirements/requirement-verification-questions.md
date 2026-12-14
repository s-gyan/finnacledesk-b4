# Requirements Verification Questions - Module 5

## Question 1: Token validation error handling
When `check_token()` encounters a malformed token (wrong number of parts, non-numeric expiry, non-hex signature), should it:

**A.** Return `("invalid", "", "")` immediately without attempting signature verification  
**B.** Return `("invalid", "", "")` only after attempting to parse and verify all parts  
**C.** Raise an exception for malformed tokens  
**D.** Other (please describe)

**Recommended: A** - Fail fast on format errors before attempting cryptographic operations, as the tests show it should return the same invalid tuple for all malformed inputs.

[Answer]:  A

---

## Question 2: Claim ID validation
The docstring says claim IDs "look like EXP-0035". Should `check_token()` validate the claim ID format strictly (must start with EXP- followed by digits)?

**A.** Yes, reject tokens with invalid claim ID formats as "invalid"  
**B.** No, only check that the parts exist; let the database handle claim ID validation  
**C.** Accept any non-empty claim ID  
**D.** Other (please describe)

**Recommended: A** - The docstring explicitly states the format, and validating early prevents invalid data from reaching the database.

[Answer]: A

---

## Question 3: Expiry boundary condition
When `now` equals `expires_at` (the exact expiry moment), should the token be:

**A.** Considered expired (return "expired")  
**B.** Still valid (return "ok")  
**C.** Other (please describe)

**Recommended: A** - The test `test_an_expired_link_is_refused` checks both `NOW - 1` and `NOW` and expects "expired" for the boundary case, treating expiry as "at or after".

[Answer]:  A

---

## Question 4: record_decision() return value on non-existent claim
If `record_decision()` is called with a claim_id that doesn't exist in the database at all, should it:

**A.** Return False (same as "already decided")  
**B.** Raise an exception  
**C.** Return True (consider it successful)  
**D.** Other (please describe)

**Recommended: A** - The guarded UPDATE with `WHERE claim_id = ? AND status = 'manager_review'` will simply match zero rows, returning False. The test `test_a_claim_that_is_not_waiting_is_never_changed` demonstrates this behavior.

[Answer]:  A

---

## Question 5: Signature encoding
The signature is described as "64 lower-case hexadecimal characters". Should `sign()`:

**A.** Always return lowercase hex (using `.hexdigest()` or `.hex()`)  
**B.** Return uppercase hex and let the caller convert  
**C.** Accept either case  
**D.** Other (please describe)

**Recommended: A** - The tests explicitly check for lowercase ("c4cc7040..."), and the docstring specifies "64 lower-case hexadecimal characters".

[Answer]:  A

---

## Question 6: Decision status mapping
The `record_decision()` function receives `new_status` as "approved" or "rejected". Should this function:

**A.** Accept any status value and update the database with it  
**B.** Validate that new_status is one of the expected values  
**C.** Look up the mapping from "approve"/"reject" to "approved"/"rejected"  
**D.** Other (please describe)

**Recommended: A** - The function signature shows it receives `new_status` directly, and `approvals.py` already does the mapping (via `DECISIONS = {"approve": "approved", "reject": "rejected"}`), so this function just stores what it receives.

[Answer]:  A

---

## Assumptions

1. **Secret key format**: The key is always 32 bytes (256 bits), as shown in the tests with `KEY = b"k" * 32`.

2. **UTF-8 encoding**: The payload for HMAC is encoded as UTF-8 before hashing.

3. **Transaction management**: `record_decision()` operates within a transaction managed by the caller (`approvals.py`), so it doesn't call commit or rollback.

4. **Token parts separator**: The token parts are always separated by exactly one dot character (`.`).

5. **Expiry timestamp format**: The expiry is always represented as Unix timestamp (seconds since epoch) in integer format.

6. **Database schema**: The `claims` table has columns `claim_id`, `status`, and `decided_by` as shown in the test database setup.
