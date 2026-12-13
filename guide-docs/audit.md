# G.U.I.D.E. Audit Trail: Module 3a

## Start, 2026-12-13T10:39:23Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read existing code and created guide-docs structure.
**Decision:** Starting Module 3a workflow from Requirements stage.

## Requirements, 2026-12-13T10:50:59Z
**Student said:** "I have given answers to all the questions. Please proceed to the requirements stage."
**Done:** Written requirements.md with goal, five functional requirements, three guardrails, and testing summary.
**Decision:** Awaiting approval of requirements.

## Requirements Approval, 2026-12-13T10:54:38Z
**Student said:** "Reviewed the requirements, can move to execution plan stage."
**Done:** Requirements approved.
**Decision:** Moving to execution plan.

## Execution Plan, 2026-12-13T11:03:37Z
**Student said:** "Proceed to the execution plan."
**Done:** Written execution-plan.md showing one file to modify (server.py), no new tests needed, and what we won't do.
**Decision:** Moving to code generation plan.

## Code Generation Plan, 2026-12-13T11:07:03Z
**Student said:** "Proceed."
**Done:** Written code-generation-plan.md with 13 steps: build the tool (Pydantic model, decorated function, read asker from meta, CSV processing, sorting) and run all tests.
**Decision:** Starting code implementation.

## Code and Test Run, 2026-12-13T11:19:19Z
**Student said:** "Yes proceed."
**Done:** Implemented get_my_expense_claims tool in server.py. All tests pass: pytest 7/7, tools_check verified E017 sees only EXP-0033 and E012 sees EXP-0031 then EXP-0027, check.py 8/8 passed.
**Decision:** Moving to Finish stage.

## Finish, 2026-12-13T11:19:34Z
**Module complete:** Module 3a - Employee Expense Claims Tool

**What was delivered:**
- Added `get_my_expense_claims` MCP tool to `finnacle_mcp_server/server.py`
- Tool returns expense claims for the requesting employee only, sorted by expense_date descending
- Zero input parameters: AI model cannot specify which employee's data to retrieve
- Reads asker_id from system metadata (`ctx.request_context.meta`), never from model
- Returns all 8 CSV fields: claim_id, employee_id, expense_date, vendor, category, amount (integer rupees), status, decided_by, submitted_on
- Errors with "Missing asker_id in request metadata" when asker not provided
- Returns empty list for employees with no claims

**Security enforced:**
- Pydantic model `GetMyExpenseClaimsInput` has no fields
- Employee ID comes from request metadata, which the AI model cannot control
- Cross-employee data access is impossible by design
- All logging to stderr only (no stdout corruption)

**All tests passed:**
- `uv run pytest tests/test_module3a.py`: 7 passed in 22.91s
- `uv run tools_check.py --as E017`: Returns only EXP-0033
- `uv run tools_check.py --as E012`: Returns EXP-0031 and EXP-0027 in correct order
- `uv run check.py`: 8/8 checks passed

**Files modified:**
- `finnacle_mcp_server/server.py`: Added imports (csv, Path), GetMyExpenseClaimsInput model, and get_my_expense_claims tool function

**Suggestion for future modules:** Consider adding filtering capabilities (by status, date range, category) once the agent layer is built in Module 3b, so employees can ask "show my pending claims" or "my claims from last month."
