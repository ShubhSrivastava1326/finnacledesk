# Requirements - Module 5: Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` that enable secure, one-time manager approval decisions. The system prevents link forgery through cryptographic signatures and prevents duplicate decisions through atomic database operations.

## Functional Requirements

### FR1: Sign payloads with HMAC-SHA256
`sign(payload, key)` creates a 64-character lowercase hexadecimal signature of the payload using HMAC-SHA256 with the given key.

**Test:** Test file calls `sign("EXP-0035.approve.1800172800", KEY)` and expects the exact hash `c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c`. Different payloads and different keys produce different signatures.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` returns a token in the format `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots.

**Test:** Test file verifies the token starts with `EXP-0035.approve.` and has exactly three dots. `check_token()` accepts it as valid.

### FR3: Validate token form and signature
`check_token(token, key, now)` validates the token structure, signature, and expiry. It returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

**Invalid if:**
- Token form is wrong: claim_id doesn't match `EXP-\d+`, decision isn't "approve" or "reject", expiry isn't 1-12 digits, signature isn't 64 hex characters
- Signature doesn't match (using `hmac.compare_digest` for constant-time comparison)

**Expired if:** `now >= expires_at`

For invalid tokens, return empty strings for claim_id and decision. For expired tokens, return the claim_id and decision.

**Test:** Test file tries changing one character in each part of the token, tries a different key, tries malformed tokens, and tries expired tokens (where now equals or exceeds expiry).

### FR4: Record decision atomically
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to 'manager', but only if `status` is still 'manager_review'. Returns True if the update changed a row (this click was first), False otherwise (already decided).

The WHERE clause includes both `claim_id = ?` AND `status = 'manager_review'`. The row count determines the return value. The function does not commit; the caller manages the transaction.

**Test:** Test file calls it once and expects True with the status changed. Calling it again (even with a different status) returns False and changes nothing. Calling it on a claim not in 'manager_review' status returns False.

## Guardrails

### G1: Prevent timing attacks on signature verification
Signatures must be compared using `hmac.compare_digest`, never with `==` or `!=`. This ensures the comparison takes constant time regardless of how many characters match, preventing attackers from guessing signatures character by character based on response time.

**Enforced:** `check_token()` uses `hmac.compare_digest` for all signature comparisons. Code review confirms no `==` comparison on signatures.

### G2: Prevent race conditions in decision recording
Two clicks at the same moment must not both succeed. The database UPDATE must include the status check in its WHERE clause, not as a separate SELECT followed by UPDATE.

**Enforced:** `record_decision()` uses a single UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. The row count returned by SQLite tells us if the row was updated. No separate read operation occurs.

### G3: Never expose the secret key
The secret key must never be printed, logged, or committed to version control. `data/approval.key` is already in `.gitignore`.

**Enforced:** None of the four functions print or log anything. The key is passed as a parameter and used only for cryptographic operations. The finish checklist includes a grep command to verify no keys are staged for commit.

## Changes

Only `links.py` changes. The four functions are implemented; all other code remains as given.

## Success Criteria

1. `uv run pytest tests/test_module5.py` passes all tests
2. `uv run pytest` passes all tests (including earlier modules)
3. `uv run approvals.py list` shows a waiting claim with Approve and Reject links
4. `uv run approvals.py decide "<approve link>"` prints "Decision recorded: approved"; running again prints "Decision already recorded"
5. `uv run check.py` passes every line
