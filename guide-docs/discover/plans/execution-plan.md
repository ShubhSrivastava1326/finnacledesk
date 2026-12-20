# Execution Plan - Module 5

## File to change

**`links.py`** - Implement the four empty functions:
1. `sign()` - HMAC-SHA256 signature
2. `make_token()` - Build token string
3. `check_token()` - Validate token
4. `record_decision()` - Atomic database update

## Implementation order

### Step 1: Implement `sign()`
This is the foundation. It takes a payload string and key bytes, returns a 64-character hex string of the HMAC-SHA256 hash. Uses Python's `hmac` and `hashlib` modules.

### Step 2: Implement `make_token()`
Builds on `sign()`. Joins claim_id, decision, and expires_at with dots, signs that string, appends the signature. Simple string formatting.

### Step 3: Implement `check_token()`
The most complex function. Validates in this order:
- Form: regex or manual parsing to check claim_id format (EXP-\d+), decision (approve|reject), expiry (1-12 digits), signature (64 hex chars)
- Signature: compute expected signature with `sign()`, compare with `hmac.compare_digest`
- Expiry: compare now with expires_at

Returns the appropriate tuple for each outcome.

### Step 4: Implement `record_decision()`
Database operation. One UPDATE statement with WHERE clause checking both claim_id and status='manager_review'. Check `cursor.rowcount` to return True (row changed) or False (no change).

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module5.py` - tests all four functions in isolation
2. **Integration test:** `uv run pytest` - ensures earlier modules still work
3. **Command-line test:** `uv run approvals.py list` - shows waiting claims with links
4. **Decision test:** `uv run approvals.py decide "<link>"` - records decision once
5. **Code quality:** `uv run check.py` - linting and style checks

## What we will not do

- We will not change any other files besides `links.py`
- We will not modify the locked test file `tests/test_module5.py`
- We will not add logging or printing to the four functions
- We will not validate inputs in `make_token()` (validation happens in `check_token()`)
- We will not add transaction management to `record_decision()` (the caller owns that)
- We will not create or manage the secret key file (that's in `approvals.py`)
