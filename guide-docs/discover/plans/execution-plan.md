# Execution plan for Module 5

## Files to change

**1. `links.py`** (the only file that changes)
   - Fill in `sign()`: use `hmac.new()` with SHA256, return the hex digest
   - Fill in `make_token()`: join the three parts with dots, sign them, append the signature
   - Fill in `check_token()`: parse the token, validate structure (claim ID format, decision, expiry digits, signature length), verify the signature with constant-time comparison, check expiry
   - Fill in `record_decision()`: execute one UPDATE with WHERE clause including `status = 'manager_review'`, return True if rowcount is 1, False if 0

## Tests to run

1. **Module 5 unit tests**: `uv run pytest tests/test_module5.py` — the locked tests that specify exact behavior
2. **All tests**: `uv run pytest` — ensure earlier modules still pass
3. **Terminal list**: `uv run approvals.py list` — verify a waiting claim shows Approve and Reject links
4. **Terminal decide**: `uv run approvals.py decide "<link>"` — verify first click records, second click reports "already recorded"
5. **Code quality**: `uv run check.py` — verify all checks pass

## What I will not do

- I will not change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- I will not add logging to `links.py` (the caller handles that)
- I will not add commit() or rollback() to `record_decision()` (the caller manages transactions)
- I will not validate that the secret key is exactly 32 bytes (the caller ensures this)
- I will not add web endpoints or modify the manager's pages (they already exist and work)

## Order of work

1. Implement `sign()` — the foundation for all other functions
2. Implement `make_token()` — depends on `sign()`
3. Implement `check_token()` — the most complex function, with structure validation, signature verification, and expiry checking
4. Implement `record_decision()` — the database operation with the guarded UPDATE
5. Run all tests and verify success criteria
