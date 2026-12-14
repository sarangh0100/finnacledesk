# Code Generation Plan: Module 4 — decide_claim()

## Steps

- [x] **Step 1:** Create helper function `_normalize_vendor(vendor: str) -> str` that converts to uppercase, strips leading/trailing spaces, and collapses multiple internal spaces to one space using `" ".join(vendor.split())`.

- [x] **Step 2:** Create helper function `_rupees(amount: float) -> str` that formats currency as "₹2,500" or "₹2,500.50" (comma-separated, two decimals only if needed).

- [x] **Step 3:** Parse `claim["expense_date"]` to a date object using `date.fromisoformat(claim["expense_date"])`.

- [x] **Step 4:** Build the duplicate-detection set by iterating through `earlier_claims`, normalizing each vendor with `_normalize_vendor()`, parsing each expense_date, and collecting `(normalized_vendor, date)` tuples in a set.

- [x] **Step 5:** Initialize an empty checks list to hold the three check result dicts.

- [x] **Step 6:** Implement FIN-001 meal limit check:
  - Get the grade from `claim["grade"]`
  - Look up the limit in `rules["meal_limit"].get(grade)`
  - If grade is unknown (empty string or not in dict), mark as failed with checked message showing unknown grade
  - Otherwise compare `claim["amount"]` against the limit
  - Append check dict with rule_id "FIN-001", name "Meal limit for grade", checked showing amount vs limit with currency and grade context, and passed bool

- [x] **Step 7:** Implement FIN-003 deadline check:
  - Calculate age in days: `(today - expense_date).days`
  - Get max_age from `rules["max_age_days"]`
  - Check if `age <= max_age`
  - Append check dict with rule_id "FIN-003", name "Expense within deadline", checked showing age and limit in days, and passed bool

- [x] **Step 8:** Implement FIN-008 duplicate check:
  - Normalize the claim's vendor
  - Create the pair `(normalized_vendor, expense_date)`
  - Check if the pair is in the earlier-claims set
  - Append check dict with rule_id "FIN-008", name "No duplicate claim", checked showing whether a duplicate was found and the vendor/date, and passed bool

- [x] **Step 9:** Determine the decision and decided_by based on check results:
  - If FIN-008 check failed (duplicate found): decision = "refused", decided_by = "FIN-008"
  - Else if FIN-003 check failed (past deadline): decision = "refused", decided_by = "FIN-003"
  - Else if all three checks passed: decision = "approved", decided_by = "AUTO-001"
  - Else (FIN-001 failed or any unclear case): decision = "manager_review", decided_by = ""

- [x] **Step 10:** Return the result dict: `{"decision": decision, "decided_by": decided_by, "checks": checks}`

- [x] **Step 11:** Remove the `raise NotImplementedError` line from `decide_claim()`.
