# Execution Plan: Module 4 — Claim Decision in Code

## Files to Modify

### `claim_rules.py`
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of three business rules:
- Parse the expense date from the claim
- Build a set of earlier claim (vendor, date) pairs for duplicate checking
- Check FIN-001: meal limit by grade
- Check FIN-003: 30-day deadline
- Check FIN-008: duplicate detection
- Determine decision and decided_by based on which checks passed
- Return the result dict with decision, decided_by, and checks list

## Tests to Run

### Unit tests
`uv run pytest tests/test_module4.py` — The locked tests for all three rules, edge cases, priority, and check transparency.

### Integration test
1. `uv run ask.py --receipt receipts/RC-14.png --as E012` — Read receipt RC-14 for employee E012
2. `uv run ask.py "Yes, file it" --as E012` — Confirm and file the claim, expecting "Approved automatically (AUTO-001)"

### Regression tests
`uv run pytest` — All tests from earlier modules must still pass.

### Code quality
`uv run check.py` — Formatting, type hints, docstrings.

## What Will Not Be Done

- No changes to the given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or the locked test file `tests/test_module4.py`.
- No new features beyond the three rules specified in the docstring.
- No additional configuration files or data files.
- This is one deliverable: the `decide_claim()` function. Any extensions or improvements will be suggested at the finish stage, not built now.
