# Requirements: Module 4 — Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim using three business rules checked in pure Python code. The function receives all data as arguments so it can be tested without files, database, or AI calls. This ensures that approval decisions are based on verifiable facts and cannot be manipulated by text on a receipt.

## Functional Requirements

### FR1: Check FIN-001 meal limit by employee grade
The claim amount must be at or below the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively (read from the rules dict). If the grade is unknown (empty string or not in the meal_limit dictionary), the check fails and the claim goes to manager review.

**Test:** Compare `claim["amount"]` against `rules["meal_limit"][claim["grade"]]`. Record what was compared with currency formatting and context (grade and limit).

### FR2: Check FIN-003 deadline (30-day maximum age)
The expense date must be at most 30 calendar days old (or the value in `rules["max_age_days"]`). Calculate age as `(today - expense_date).days`. An age of 30 days passes; 31 days fails.

**Test:** Parse `claim["expense_date"]` as a date using `date.fromisoformat()`, subtract from `today`, and check `<= max_age_days`. Record the age in days and the limit.

### FR3: Check FIN-008 duplicate detection
Refuse a claim if an earlier claim by the same employee has the same vendor name and expense date. Vendor names match when normalized: convert to uppercase, strip leading/trailing spaces, and collapse multiple spaces to one. Build a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims` once at the start, so each duplicate check is a single set lookup.

**Test:** Normalize the claim's vendor, pair it with the expense_date, and check membership in the earlier-claims set. Record whether a duplicate was found and with which vendor/date.

### FR4: Decision logic
Check the three rules in order: FIN-001, FIN-003, FIN-008. All three checks are always performed and recorded.

- **Refused** with decided_by "FIN-008" if a duplicate is found.
- **Refused** with decided_by "FIN-003" if past the deadline (and not a duplicate).
- **Approved** with decided_by "AUTO-001" only if all three checks pass.
- **Manager review** with decided_by "" (empty string) in all other cases: amount over the limit, unknown grade, or any other unclear situation.

Duplicate detection (FIN-008) takes priority over the deadline (FIN-003) when deciding which refusal reason to report.

**Test:** Return a dict with `{"decision": ..., "decided_by": ..., "checks": [...]}` where each check is `{"rule_id": ..., "name": ..., "checked": ..., "passed": ...}`.

## Guardrails

**G1: Pure function**  
`decide_claim()` makes no AI calls, reads no files, accesses no database, and reads no system clock. All inputs arrive as arguments. This ensures decisions are deterministic, testable, and cannot be influenced by external state or prompt injection.

**Code enforcement:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today`. No imports of `os`, `pathlib`, `sqlite3`, or AI client libraries inside the function.

**G2: Never approve unclear cases**  
Any situation that is not clearly allowed goes to manager review, never to automatic approval. Examples: amount over the limit, grade not found in the rules, missing data.

**Code enforcement:** The decision logic returns "approved" only when all three checks pass. Any failed check that is not a clear refusal (duplicate or deadline) results in "manager_review".

**G3: Transparent checking**  
Every check records what was compared and whether it passed, so a human can verify the decision. The employee and manager see why a claim was approved, refused, or escalated.

**Code enforcement:** Each check dict includes a "checked" field with a human-readable description of what was evaluated (amounts with currency, dates with age, vendor names). The checks list is returned in every result.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module4.py`**: The locked tests cover all three rules, edge cases (at the limit, one rupee over, 30 vs 31 days), duplicate detection with normalization, priority (duplicate beats deadline), unknown grade, and check transparency.

2. **Integration test with RC-14**: Running `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` files a claim that passes all rules and results in "Approved automatically (AUTO-001)".

3. **All earlier tests pass**: `uv run pytest` runs tests from Modules 1-3 to ensure no regressions.

4. **Code quality**: `uv run check.py` validates formatting, type hints, and docstring coverage.

The module is complete when all four success criteria pass with real output shown.
