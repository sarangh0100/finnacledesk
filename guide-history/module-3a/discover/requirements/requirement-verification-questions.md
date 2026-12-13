# Requirements Verification Questions: Module 3a

## Question 1: Date sorting order
When returning claims "newest first," should the tool sort by `expense_date` (when the expense occurred) or `submitted_on` (when the claim was filed)?

A. Sort by `expense_date` (when the money was spent)
B. Sort by `submitted_on` (when the claim was filed)
C. Sort by whichever date is newer for each claim
D. Other (please describe)

**Recommended:** B - Sort by `submitted_on`, because employees typically want to see their most recently filed claims first, matching the natural order of "what did I just submit?"

[Answer]: A - The expense date, so 'my last claim' is the first one

---

## Question 2: Return format for empty results
What should the tool return when an employee has no claims (or when the asker_id is unknown)?

A. An empty JSON list `[]`
B. A JSON object with a message like `{"claims": [], "message": "No claims found"}`
C. Raise an error
D. Other (please describe)

**Recommended:** A - An empty list `[]`, which is the simplest format and matches the pattern that "claims for this employee" is simply an empty set, not an error condition.

[Answer]: A - An empty list `[]`, which is the simplest format and matches the pattern that "claims for this employee" is simply an empty set, not an error condition.

---

## Question 3: Error message specificity
When the tool is called without an asker_id in the request meta, the error should indicate the problem. How specific should it be?

A. Generic: "Authentication required"
B. Specific: "Missing asker_id in request metadata"
C. Very specific: "The asker_id was not provided in the request's _meta. This is a system error."
D. Other (please describe)

**Recommended:** C - Very specific, because this error indicates a programming mistake (the desk or test harness failed to provide asker_id), not a user authentication issue. Clear error messages help debugging.

[Answer]: B. Specific: "Missing asker_id in request metadata"

---

## Question 4: Status field values
The CSV has status values like "approved" and "pending". Should the tool validate or transform these in any way?

A. Return the status exactly as it appears in the CSV
B. Normalize to uppercase (APPROVED, PENDING)
C. Map to full descriptions ("Claim Approved", "Awaiting Approval")
D. Other (please describe)

**Recommended:** A - Return exactly as stored in CSV. The data is already clean and consistent, and transforming it adds complexity without clear benefit for this module.

[Answer]: A - Return exactly as stored in CSV. The data is already clean and consistent, and transforming it adds complexity without clear benefit for this module.

---

## Question 5: Amount field format
The CSV has amounts like `650` and `4200`. Should these be returned as:

A. Numbers (integers): `650`
B. Numbers (floats): `650.0`
C. Strings with currency symbol: `"₹650"`
D. Other (please describe)

**Recommended:** A - Numbers as integers, matching the CSV format. The tool's description will specify "amounts in rupees" so the AI model knows the unit. String formatting belongs in the UI layer, not the data layer.

[Answer]:  A - Numbers as integers, matching the CSV format. The tool's description will specify "amounts in rupees" so the AI model knows the unit. String formatting belongs in the UI layer, not the data layer.

---

## Question 6: Field inclusion
Should the tool return all fields from the CSV, or only a subset?

A. All fields from the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on)
B. Only fields relevant to the employee (omit decided_by since it's internal)
C. Only the essential fields (claim_id, expense_date, amount, status)
D. Other (please describe)

**Recommended:** A - All fields. The tests expect all eight fields, and employees may reasonably want to see who decided their claim (decided_by) even if it's often AUTO-001. Hiding data without a clear security or privacy reason creates confusion.

[Answer]: A - All fields. The tests expect all eight fields, and employees may reasonably want to see who decided their claim (decided_by) even if it's often AUTO-001. Hiding data without a clear security or privacy reason creates confusion.

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **CSV structure is stable**: The column names and order in `expense_claims.csv` won't change during this module.

2. **Employee IDs are unique and valid**: Every employee_id in the claims CSV corresponds to a real employee (even if not all employees have claims).

3. **No pagination needed**: The tool returns all claims for one employee in a single response. Based on the test data, employees have 1-2 claims, so pagination isn't needed yet.

4. **CSV encoding is UTF-8**: The CSV files use UTF-8 encoding with standard comma delimiters.

5. **Date format in CSV is consistent**: All dates in the CSV are already in YYYY-MM-DD format.

6. **No concurrent modification**: The CSV file won't be modified while the tool is reading it (no file locking needed for this learning module).

Please review these questions and assumptions. Write your answers in the `[Answer]:` lines above.
