# Code Generation Plan: Module 5

## Step 1: Import required modules at the top of links.py
- [x] Add `import hmac` after the existing imports
- [x] Add `import hashlib` after the hmac import
- [x] Add `import re` for pattern matching claim IDs

## Step 2: Implement sign() function
- [x] Encode the payload string to UTF-8 bytes
- [x] Create HMAC object using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest as a string using `.hexdigest()`
- [x] Verify it returns 64 lowercase hex characters

## Step 3: Implement make_token() function
- [x] Join claim_id, decision, and expires_at with dots to create the payload
- [x] Convert expires_at (int) to string for joining
- [x] Call `sign()` to generate the signature
- [x] Return the payload concatenated with a dot and the signature

## Step 4: Implement check_token() function - Part A: Format validation
- [x] Split the token by dots and check for exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, and signature from the parts
- [x] Validate claim_id matches pattern `EXP-\d+` using regex
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str contains only digits using `.isdigit()`
- [x] Validate signature is exactly 64 characters of lowercase hex using regex `[0-9a-f]{64}`
- [x] Return `("invalid", "", "")` if any validation fails

## Step 5: Implement check_token() function - Part B: Signature verification
- [x] Reconstruct the payload by joining the first three parts with dots
- [x] Compute the expected signature using `sign(payload, key)`
- [x] Compare using `hmac.compare_digest(expected_signature, provided_signature)`
- [x] Return `("invalid", "", "")` if signatures don't match

## Step 6: Implement check_token() function - Part C: Expiry check
- [x] Convert expiry_str to int
- [x] Compare `now >= expires_at` to determine if expired
- [x] Return `("expired", claim_id, decision)` if expired
- [x] Return `("ok", claim_id, decision)` if valid and not expired

## Step 7: Implement record_decision() function
- [x] Execute UPDATE statement with WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters `(new_status, claim_id)` to the execute method
- [x] Get the cursor returned by execute
- [x] Check `cursor.rowcount` to see how many rows were updated
- [x] Return `True` if rowcount is 1 (first click), `False` if 0 (already decided or doesn't exist)

## Step 8: Run tests incrementally
- [x] Run `uv run pytest tests/test_module5.py` to verify all functions work
- [x] Fix any test failures before proceeding

## Step 9: Run full test suite
- [x] Run `uv run pytest` to ensure no regressions in earlier modules
- [x] Fix any failures

## Step 10: Run code quality checks
- [x] Run `uv run check.py` to verify formatting, type hints, and linting
- [x] Fix any issues reported

## Step 11: Test the approval flow end-to-end
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Run `uv run approvals.py decide "<approve link>"` to test first click
- [x] Run the same command again to verify second click returns "already recorded"
