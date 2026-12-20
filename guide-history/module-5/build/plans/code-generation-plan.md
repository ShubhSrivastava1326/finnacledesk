# Code Generation Plan - Module 5

## Step 1: Implement `sign()` function
- [x] Import `hmac` and `hashlib` at the top of links.py
- [x] Convert payload string to bytes using UTF-8 encoding
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get hex digest and return as lowercase string
- [x] Remove the NotImplementedError

**Why this order:** This is the simplest function and is used by the others, so we build from the foundation up.

## Step 2: Implement `make_token()` function
- [x] Join claim_id, decision, and expires_at with dots to create payload
- [x] Convert expires_at (int) to string for the payload
- [x] Call `sign(payload, key)` to get the signature
- [x] Return payload + "." + signature
- [x] Remove the NotImplementedError

**Why this order:** Now that sign() works, we can build tokens. This function is straightforward string formatting.

## Step 3: Implement `check_token()` function
- [x] Import `re` module at the top of links.py for regex pattern matching
- [x] Strip whitespace from token and handle empty/None tokens
- [x] Split token by dots, verify exactly 4 parts
- [x] Validate claim_id format matches `EXP-\d+` using regex
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry is 1-12 digits using regex
- [x] Validate signature is exactly 64 hexadecimal characters using regex
- [x] If form invalid, return ("invalid", "", "")
- [x] Compute expected signature using `sign(first_three_parts, key)`
- [x] Compare signatures using `hmac.compare_digest(computed_sig, token_sig)` (both as strings)
- [x] If signature doesn't match, return ("invalid", "", "")
- [x] Convert expiry string to int and compare with now
- [x] If now >= expiry, return ("expired", claim_id, decision)
- [x] Otherwise return ("ok", claim_id, decision)
- [x] Remove the NotImplementedError

**Why this order:** This is the most complex function, requiring validation in the correct sequence: form → signature → expiry. We use constant-time comparison for security.

## Step 4: Implement `record_decision()` function
- [x] Create UPDATE SQL: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Execute the UPDATE with parameters (new_status, claim_id)
- [x] Get the cursor object from execute() result
- [x] Check cursor.rowcount: if it's 1, return True; otherwise return False
- [x] Remove the NotImplementedError

**Why this order:** This is the last piece. The WHERE clause with both conditions ensures "first click wins" atomically. The rowcount tells us if we changed anything.

## Step 5: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` to verify all four functions work
- [x] Run `uv run pytest` to ensure no regressions in earlier modules
- [ ] Run `uv run check.py` to verify code quality
- [ ] Test through the command line: `uv run approvals.py list` and `uv run approvals.py decide`

## Key implementation notes

**Security consideration - constant-time comparison:** We use `hmac.compare_digest()` instead of `==` because a regular string comparison would stop at the first mismatched character and return immediately. An attacker could measure how long the comparison takes and guess the signature byte by byte. `hmac.compare_digest()` always takes the same amount of time regardless of where the difference is, preventing this timing attack.

**Race condition prevention:** The UPDATE statement's WHERE clause includes `status = 'manager_review'`. When two requests arrive simultaneously, SQLite's transaction mechanism ensures only one UPDATE will find a row matching both conditions. The second one will find the status already changed and return 0 rows affected. No separate SELECT needed - the database handles the atomicity.
