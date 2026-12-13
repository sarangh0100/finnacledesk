# Requirements Verification Questions — Module 4

## Question 1: Duplicate check normalization
When normalizing vendor names for duplicate checking, should I:
A. Convert to lowercase and collapse multiple spaces to one space
B. Convert to lowercase, strip leading/trailing spaces, and collapse internal spaces
C. Convert to uppercase and strip all spaces completely
D. Other (please describe)

**Recommended:** B — This matches common business practice: "Cafe  Aroma " becomes "cafe aroma" which will match "CAFE AROMA". Keeps readability in checks while being forgiving.

[Answer]: C - Convert to uppercase and strip all spaces completely. Also collapse multiple spaces to one space.

## Question 2: Date parsing
The expense_date arrives as a string in claim (YYYY-MM-DD format, from the docstring and tests). Should I:
A. Parse it with `datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`
B. Use `date.fromisoformat(claim["expense_date"])`
C. Assume it's already a date object
D. Other (please describe)

**Recommended:** B — `date.fromisoformat()` is the standard way to parse ISO date strings and handles YYYY-MM-DD cleanly without a format string.

[Answer]: B — `date.fromisoformat()` is the standard way to parse ISO date strings and handles YYYY-MM-DD cleanly without a format string.

## Question 3: Check output detail
For the "checked" field in each check result, what level of detail should I provide:
A. Brief: "₹2,600 vs ₹2,500 limit"
B. Detailed: "Amount ₹2,600 against meal limit ₹2,500 for grade 3"
C. Minimal: "2600 > 2500"
D. Other (please describe)

**Recommended:** B — The employee and manager reading the decision need to understand what was compared. Currency formatting and context (grade, limit type) make it clear why a decision was made.

[Answer]: B — The employee and manager reading the decision need to understand what was compared. Currency formatting and context (grade, limit type) make it clear why a decision was made.

## Question 4: Order of refusal
When both the deadline and duplicate checks fail, the docstring says "refused if duplicate, else FIN-003 if past deadline". Should I:
A. Check duplicate first, return immediately if found (never check the deadline for a duplicate)
B. Check all three rules always, then pick FIN-008 over FIN-003 when deciding which refusal to report
C. Other (please describe)

**Recommended:** A — The docstring says "in this order" and gives duplicate priority. Checking and returning early is simpler and matches "a duplicate wins over the deadline" (test). We still record all checks for transparency.

[Answer]: B. Check all three rules always, then pick FIN-008 over FIN-003 when deciding which refusal to report

## Question 5: Unknown or missing grade
When the grade is "" (empty string) or not in the meal_limit dictionary, should the FIN-001 check:
A. Report passed=False and decision="manager_review"
B. Report passed=False and decision="refused"
C. Skip the check entirely
D. Other (please describe)

**Recommended:** A — The docstring says "anything not clearly fine goes to manager_review, never to approval". An unknown grade isn't fine, but refusing would be harsh without a person looking. The check fails, triggering review.

[Answer]: A — The docstring says "anything not clearly fine goes to manager_review, never to approval". An unknown grade isn't fine, but refusing would be harsh without a person looking. The check fails, triggering review.

## Question 6: Deadline calculation
"30 days passes, 31 fails" means the age is calculated as:
A. `(today - expense_date).days <= max_age_days`
B. `(today - expense_date).days < max_age_days`
C. Other (please describe)

**Recommended:** A — "30 days old passes" (test) means a claim from 30 days ago is still good. That's `<=`. On day 31 it fails.

[Answer]: A. `(today - expense_date).days <= max_age_days`  "30 days old passes" (test) means a claim from 30 days ago is still good. That's `<=`. On day 31 it fails.

---

## Assumptions

1. **The claim dict structure is as documented:** employee_id, grade, vendor, expense_date (YYYY-MM-DD string), amount (number).

2. **Rules dict structure matches the test fixture:** `{"meal_limit": {"1": 1500.0, ...}, "max_age_days": 30}`.

3. **Earlier claims structure:** Each dict has at least vendor (string) and expense_date (string in YYYY-MM-DD).

4. **Today is a date object:** Already `datetime.date`, not a string.

5. **Amount is numeric:** Already a float or int, not a string needing parsing.

6. **Check order matters for the checks list:** FIN-001, FIN-003, FIN-008, as shown in the test assertion.

7. **All three checks appear in the result every time,** even if one causes an early refusal. This gives full transparency about what was evaluated.
