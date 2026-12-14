# Code generation plan for Module 5

## Implementation steps

### Step 1: Import required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` for token validation

### Step 2: Implement sign()
- [x] Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)` to create the HMAC
- [x] Call `.hexdigest()` to get the 64-character lowercase hex string
- [x] Return the hex string

### Step 3: Implement make_token()
- [x] Build the payload by joining `claim_id`, `decision`, and `str(expires_at)` with dots
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `payload + "." + signature`

### Step 4: Implement check_token()
- [x] Split the token by dots; if not exactly 4 parts, return `("invalid", "", "")`
- [x] Extract `claim_id`, `decision`, `expiry_str`, `provided_sig` from the parts
- [x] Validate claim_id format: must match `EXP-\d+` pattern (uppercase EXP, hyphen, digits)
- [x] Validate decision: must be exactly "approve" or "reject"
- [x] Validate expiry_str: must be 1-12 digits
- [x] Validate signature: must be exactly 64 characters, all in `0-9a-f`
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Parse expiry_str to int (call it `expires_at`)
- [x] Check if expired: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Rebuild the payload from the first three parts
- [x] Call `sign(payload, key)` to get `expected_sig`
- [x] Use `hmac.compare_digest(provided_sig, expected_sig)` for constant-time comparison
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] If everything passes, return `("ok", claim_id, decision)`

### Step 5: Implement record_decision()
- [x] Execute `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters `(new_status, claim_id)`
- [x] Get the cursor's `rowcount` attribute
- [x] Return `True` if `rowcount == 1`, `False` if `rowcount == 0`
- [x] Do not call `commit()` or `rollback()`

### Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests pass
- [x] Run `uv run approvals.py list` and verify a waiting claim shows with links
- [x] Run `uv run approvals.py decide "<approve link>"` twice and verify first says "recorded", second says "already recorded"
- [x] Run `uv run check.py` and verify all checks pass
