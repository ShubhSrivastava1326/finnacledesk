# Requirements Verification Questions - Module 5

## Question 1: Signature comparison behavior
When `check_token()` compares signatures using `hmac.compare_digest`, should we convert both the computed signature and the token's signature to the same format (bytes or string) before comparison?

**Options:**
A. Convert both to bytes before comparison
B. Convert both to strings before comparison (recommended)
C. Keep them in their original format
D. Other (please describe)

**Recommendation:** B - Convert both to strings (hex format) since the token signature is already a hex string, and this keeps the code simpler.

**Why:** The signature in the token is a 64-character hex string. We'll compute a signature and convert it to hex string format, so comparing both as strings is natural and correct for `hmac.compare_digest`.

[Answer]:

---

## Question 2: Token validation order
When validating a token in `check_token()`, in what order should we check for problems?

**Options:**
A. Form validation → Signature check → Expiry check
B. Form validation → Expiry check → Signature check (recommended)
C. Signature check → Form validation → Expiry check
D. Other (please describe)

**Recommendation:** A - Check form first, then signature, then expiry. This is the natural order: we can't check the signature or expiry if the form is wrong, and we should verify authenticity (signature) before checking time-based validity.

**Why:** If the form is invalid, we can't extract the parts to check. The signature check proves the token came from us. Only after those should we check if it's expired.

[Answer]:

---

## Question 3: Empty or whitespace-only claim_id or decision handling
If `make_token()` receives an empty string for `claim_id` or `decision`, should it raise an error or just build the token anyway?

**Options:**
A. Raise ValueError for empty claim_id or decision
B. Build the token anyway and let validation catch it later (recommended)
C. Use assert statements to catch it in testing
D. Other (please describe)

**Recommendation:** B - Build the token anyway. The docstrings don't require validation in `make_token()`, and `check_token()` will catch malformed tokens. This keeps `make_token()` simple.

**Why:** The contract in the docstrings doesn't say `make_token()` validates its inputs. `check_token()` already validates form, so that's the right place for this check.

[Answer]:

---

## Question 4: Database error handling in record_decision
If the UPDATE in `record_decision()` raises a database error (e.g., foreign key violation, claim doesn't exist), should we catch it and return False, or let it propagate?

**Options:**
A. Let database errors propagate (recommended)
B. Catch all database errors and return False
C. Catch specific errors (claim not found) and return False, let others propagate
D. Other (please describe)

**Recommendation:** A - Let errors propagate. The docstring says the function returns True if this click was first, False if already decided. Database errors are a different category and should propagate so the caller (approvals.py) knows something went wrong.

**Why:** False means "already decided," not "something broke." The transaction in `approvals.py` will roll back on exceptions, which is the right behavior for errors.

[Answer]:

---

## Question 5: Maximum expiry value
The expiry is stored as seconds since 1970 (Unix timestamp). Should we validate that it fits in a reasonable range?

**Options:**
A. No validation, accept any integer (recommended)
B. Reject timestamps before year 2000 or after year 2100
C. Reject negative timestamps
D. Other (please describe)

**Recommendation:** A - No validation. The docstrings don't require it, and the tests use realistic values. The given code in `approvals.py` controls the expiry value, so invalid values won't appear in practice.

**Why:** The contract doesn't mention this, and adding validation would complicate code that works with the given system. The tests don't check for edge cases here.

[Answer]:

---

## Assumptions

1. **Claim ID format:** Claim IDs match the pattern `EXP-\d+` (checked in `check_token()`).

2. **Decision values:** Valid decisions are "approve" and "reject" only (checked in `check_token()`).

3. **Signature length:** A valid signature is exactly 64 hexadecimal characters (checked in `check_token()`).

4. **Expiry format:** The expiry in a token is a 1-12 digit integer (checked in `check_token()`).

5. **Thread safety:** `record_decision()` relies on SQLite's transaction mechanism for thread safety; we don't add Python-level locks.

6. **Character encoding:** All token parts use UTF-8 encoding when converting to bytes for the signature.
