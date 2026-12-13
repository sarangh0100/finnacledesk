# Execution Plan: Module 3a

## Files to Add or Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. The addition includes:
- A Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero parameters)
- The tool function decorated with `@mcp.tool()`
- Logic to read `asker_id` from `ctx.request_context.meta` and raise an error if missing
- Code to read `data/expense_claims.csv`, filter by `employee_id == asker_id`, sort by `expense_date` descending, and return as JSON

The existing code (imports, `search_handbook` tool, logger setup) remains unchanged.

## Tests to Write

No new test files needed. The locked test file `tests/test_module3a.py` already contains all required tests:
- Tool exists in MCP server
- Returns only the requesting employee's claims
- Sorts by expense_date, newest first
- Includes all eight expected fields
- Has zero input parameters
- Errors when asker_id is missing
- Returns empty list for unknown employees

## What We Will NOT Do

- Change any given files: `mcp_runtime.py`, `tests/test_module3a.py`, `data/expense_claims.csv`, `data/employees.csv`
- Modify the existing `search_handbook` tool or any other existing code in `server.py`
- Add pagination or filtering capabilities beyond "all claims for this employee"
- Add CSV validation or error handling for malformed CSV data (the CSV is clean test data)
- Add a separate module or file for CSV reading (keep it simple in the tool function)
- Create additional test files (the locked tests are sufficient for this module)
- Modify `pyproject.toml` or any dependencies
