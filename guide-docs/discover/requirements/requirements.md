# Requirements for Module 5: Signed links and "first click wins"

## Goal

Enable the manager to approve or reject expense claims through secure, time-limited links. Each link carries a cryptographic signature that prevents forgery, and the system records only the first decision, even if the manager clicks twice or two clicks arrive simultaneously.

## Functional requirements

**FR1: Sign a payload with HMAC-SHA256**
`sign(payload, key)` computes the HMAC-SHA256 of the payload (UTF-8 text) using the secret key, and returns it as 64 lowercase hexadecimal characters. This signature proves the token came from the desk and hasn't been altered.

**FR2: Create a signed token**
`make_token(claim_id, decision, expires_at, key)` builds a token in the form `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots. The token is what goes into an Approve or Reject link.

**FR3: Validate a token's structure and signature**
`check_token(token, key, now)` returns `("ok", claim_id, decision)` if the token has the correct structure (EXP-prefix claim ID, "approve" or "reject" decision, digits for expiry, 64-character hex signature) and the signature matches. If the structure or signature is wrong, it returns `("invalid", "", "")`. If the token is valid but the expiry has passed (now >= expires_at), it returns `("expired", claim_id, decision)`. Signatures are compared with `hmac.compare_digest()` to prevent timing attacks.

**FR4: Record the first decision atomically**
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by` to 'manager', but only if the claim's status is still 'manager_review'. The UPDATE uses a WHERE clause that includes `status = 'manager_review'`, so the database ensures only one concurrent call succeeds. The function returns True if one row was updated (this was the first click), False if zero rows were updated (someone already decided). It does not commit; the caller manages the transaction.

## Guardrails

**G1: A forged or altered link cannot succeed**
Any change to a token—the claim ID, the decision, the expiry, or any character in the signature—makes the signature invalid. `check_token()` refuses it, and no decision is recorded. This is enforced by HMAC-SHA256 cryptography: without the secret key, an attacker cannot create a valid signature.

**G2: Only the first decision is recorded**
If the manager clicks Approve twice, or clicks Approve and then Reject, the second click changes nothing. This is enforced by the guarded UPDATE in `record_decision()`: the WHERE clause requires `status = 'manager_review'`, so after the first click changes the status to 'approved' or 'rejected', subsequent UPDATEs match zero rows. The database's row-level locking ensures two simultaneous clicks cannot both succeed.

**G3: Timing attacks are prevented**
`check_token()` uses `hmac.compare_digest()` instead of `==` to compare signatures. This constant-time comparison ensures the time taken doesn't reveal how many characters of a forged signature were correct, making it harder for an attacker to guess the signature byte by byte.

## Testing

**T1: Signature correctness** (`test_the_signature_is_hmac_sha256_in_hex`): sign() produces the expected 64-character hex output for a known payload and key, different signatures for different inputs or keys, and all characters are hexadecimal.

**T2: Valid token acceptance** (`test_a_good_link_works`): A token made by make_token() has the correct structure and check_token() returns `("ok", claim_id, decision)`.

**T3: Tampered token rejection** (`test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`): Changing any character, using the wrong key, or malformed structure all return `("invalid", "", "")`.

**T4: Expired token handling** (`test_an_expired_link_is_refused`): A token with an expiry in the past, or exactly equal to now, returns `("expired", claim_id, decision)`.

**T5: First click wins** (`test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`): The first call to record_decision() returns True and updates the claim. A second call returns False and leaves the status unchanged.

**T6: Non-waiting claims are never changed** (`test_a_claim_that_is_not_waiting_is_never_changed`): If a claim's status is not 'manager_review', record_decision() returns False and changes nothing.
