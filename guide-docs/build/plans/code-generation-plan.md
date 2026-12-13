# Code Generation Plan: Module 3a

## Steps

- [x] **Step 1:** Create the Pydantic input model `GetMyExpenseClaimsInput` with no fields, following the pattern of `SearchHandbookInput`. This enforces that the tool accepts zero arguments.

- [x] **Step 2:** Add the tool function `get_my_expense_claims` with the `@mcp.tool()` decorator and a `Context` parameter. Write the docstring for the AI model: describe what the tool returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and state explicitly that it takes no input.

- [x] **Step 3:** Inside the tool function, read `asker_id` from the request metadata using `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is `None`, raise a `ValueError` with the message "Missing asker_id in request metadata".

- [x] **Step 4:** Log the call to `logger.info()` (not `print()`), showing which employee is asking, following the same pattern as `search_handbook`.

- [x] **Step 5:** Read `data/expense_claims.csv` using Python's `csv.DictReader`. Build the absolute path using `Path(__file__).parent.parent / "data" / "expense_claims.csv"` so it works regardless of where the server is started from.

- [x] **Step 6:** Filter the claims where `employee_id` matches `asker_id`. Collect them into a list of dictionaries.

- [x] **Step 7:** Convert the `amount` field from string to integer for each claim (CSV reader returns strings).

- [x] **Step 8:** Sort the claims by `expense_date` in descending order (newest first).

- [x] **Step 9:** Return the sorted list as JSON using `json.dumps()` with `ensure_ascii=False`, matching the pattern of `search_handbook`.

- [x] **Step 10:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass.

- [x] **Step 11:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033.

- [x] **Step 12:** Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order.

- [x] **Step 13:** Run `uv run check.py` and verify every line passes.
