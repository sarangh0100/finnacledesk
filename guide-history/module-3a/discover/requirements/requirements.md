# Requirements: Module 3a - Employee Expense Claims Tool

## Goal

Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims from the CSV data file. The tool enforces a critical security boundary: each employee sees only their own claims, with no way for the AI model to request another employee's data.

## Functional Requirements

### FR1: Return claims for the requesting employee only
The tool returns all expense claims where `employee_id` matches the requesting employee, sorted by `expense_date` descending (newest expense first). If the employee has no claims, return an empty list `[]`.

**Test:** Call the tool as E017 and verify it returns only EXP-0033. Call as E012 and verify it returns EXP-0031 and EXP-0027 in that order (2026-12-02 before 2026-11-20).

### FR2: No model-controlled input parameters
The tool accepts no input arguments. The AI model cannot specify which employee's claims to retrieve. This is enforced by a Pydantic model that defines no fields.

**Test:** Inspect the tool's `inputSchema` and verify the `properties` object is empty or absent.

### FR3: Read asker from system metadata
The tool reads the requesting employee's ID from `ctx.request_context.meta.asker_id`, which the desk's MCP runtime sets. This is system-level data that the AI model never sees or controls.

**Test:** Call the tool with `asker_id` in the request's `_meta` and verify claims are filtered correctly. Call without `_meta.asker_id` and verify an error is raised.

### FR4: Return all claim fields
Each claim includes all eight fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are returned as strings in YYYY-MM-DD format. Amounts are integers representing rupees. Status values are returned exactly as stored in the CSV (lowercase: "approved", "pending").

**Test:** Retrieve E017's claim and verify all eight fields are present with the correct values and formats.

### FR5: Error on missing asker
If `asker_id` is not present in the request metadata, the tool raises an error with the message "Missing asker_id in request metadata". This indicates a system integration error, not a user authentication problem.

**Test:** Call the tool without providing `asker_id` in `_meta` and verify the error message contains "asker".

## Guardrails: What Must Never Happen

### G1: Cross-employee data access
**Risk:** An employee sees another employee's expense claims.  
**How code prevents it:** The tool accepts zero input parameters and reads `asker_id` from `ctx.request_context.meta`, which the AI model cannot control. The filter `employee_id == asker_id` is applied in the tool's code, not based on model output.  
**Test:** Verify the tool's input schema has no properties. Call as different employees and confirm each sees only their own claims.

### G2: Leaking data via standard output
**Risk:** A print statement or log to stdout breaks the MCP protocol, causing the connection to fail or data to leak into the protocol stream.  
**How code prevents it:** All logging uses `logger.info()` or `logger.error()`, which write to stderr by default. No `print()` statements are used.  
**Test:** Run the tool and verify the MCP connection remains stable. Check that only valid JSON responses are returned.

### G3: Using the wrong library version
**Risk:** Using a different MCP version than the pinned `mcp==1.30.0` could cause incompatibility with the desk's MCP runtime.  
**How code prevents it:** The tool is added to the existing `server.py` which already imports from `mcp`. The `pyproject.toml` pins `mcp==1.30.0`.  
**Test:** Verify `pyproject.toml` contains `mcp==1.30.0`. Run `uv run pytest tests/test_module3a.py` to confirm compatibility.

## Testing Summary

- Unit tests: `uv run pytest tests/test_module3a.py` must pass all tests.
- Manual verification: `uv run tools_check.py --as E017` returns only EXP-0033.
- Manual verification: `uv run tools_check.py --as E012` returns EXP-0031 and EXP-0027 in that order.
- Code quality: `uv run check.py` passes all checks.
