# Requirements verification questions for Module 5

## Questions

**Question 1: Error handling in sign()**
When `sign()` receives invalid input (empty payload, None for key), should it:
- A) Return an empty string (recommended)
- B) Raise a ValueError
- C) Assume Python's hmac module will handle it naturally
- D) Other (please describe)

Recommended: C. The hmac module handles bytes/string conversion, and the caller (make_token) controls the inputs, so we trust the standard library's error messages.

[Answer]: C. The hmac module handles bytes/string conversion, and the caller (make_token) controls the inputs, so we trust the standard library's error messages.

**Question 2: Token validation strictness in check_token()**
The claim ID format is "EXP-" followed by digits (like "EXP-0035"). Should check_token():
- A) Accept any claim ID that starts with uppercase letters and a hyphen, then digits
- B) Strictly require the "EXP-" prefix (recommended)
- C) Accept any non-empty claim ID
- D) Other (please describe)

Recommended: B. The docstring says "claim IDs look like EXP-0035" and the tests use that format, so we enforce it. This catches mistakes early.

[Answer]: B. The docstring says "claim IDs look like EXP-0035" and the tests use that format, so we enforce it. This catches mistakes early.

**Question 3: Expiry boundary condition**
When now equals the expiry timestamp exactly (now == expires_at), should the token be:
- A) Valid (not expired yet)
- B) Expired (the moment has passed) (recommended)
- C) Other (please describe)

Recommended: B. The docstring says "now is at or after the expiry", and the test checks that a token with expiry == now is expired. Security favors strict boundaries.

[Answer]: B. The docstring says "now is at or after the expiry", and the test checks that a token with expiry == now is expired. Security favors strict boundaries.

## Assumptions

1. **Character encoding:** The payload for HMAC signing is UTF-8 encoded text, as stated in the docstring.

2. **Signature format:** The signature is exactly 64 lowercase hexadecimal characters (0-9, a-f), representing 32 bytes of HMAC-SHA256 output.

3. **Token structure:** A valid token has exactly three dots, forming four parts: claim_id.decision.expiry.signature. Any other structure is invalid.

4. **Decision values:** The only valid decision values are "approve" and "reject" (lowercase). The tests and approvals.py use these exact strings.

5. **Expiry format:** The expiry is a positive integer (Unix timestamp in seconds), written as digits without leading zeros or other formatting. The docstring says "\d{1,12}" which covers timestamps up to year 5138.

6. **Signature comparison:** We use `hmac.compare_digest()` for constant-time comparison to prevent timing attacks, even though the system runs on 127.0.0.1 only. This is defense-in-depth.

7. **Transaction management:** `record_decision()` does not call commit() or rollback(). The caller (approvals.decide) manages the transaction with BEGIN IMMEDIATE, and either commits or rolls back based on our return value.

8. **Database state:** The guarded UPDATE in `record_decision()` relies on the status being exactly 'manager_review' (not 'approved', 'rejected', 'refused', etc.). The WHERE clause ensures atomicity: only one concurrent call can change a waiting claim.

9. **Return value meaning:** `record_decision()` returns True if exactly one row was updated (this was the first click), False if zero rows were updated (someone already decided).

10. **No logging in links.py:** Since links.py has no logger and contains only the four functions, we don't add logging. The caller (approvals.py) logs the outcomes.
