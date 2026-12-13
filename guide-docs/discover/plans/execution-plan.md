# Module 3b: Execution plan

## Files to change (in order)

### 1. guard.py
Fill in `refusal_for(text, asker_id)`:
- Use `re.findall(r'\b[eE]\d{3}\b', text)` to find all staff IDs in the message (matches E012, e012, E017, etc.)
- Convert each found ID and the asker_id to uppercase for case-insensitive comparison
- If any found ID is not the asker's ID, return `{"title": "Access denied", "reason": "You can only view your own information"}`
- Otherwise return `None`

This is about 8 lines of code. No imports are needed beyond `re` (already a standard library module).

### 2. agent.py
Fill in `answer(session, text, asker_id)`:
- Import `langgraph` classes: `StateGraph`, `END`, and `Annotated` with `add` from `operator`
- Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define the state schema as a dict with these fields (using `Annotated` with `add` for the numeric fields that accumulate):
  - `contents`: list of Gemini `Content` objects (the conversation)
  - `tools`: list of MCP tools (from `list_tools()`)
  - `steps`: list of step dicts (what happened)
  - `ai_calls`: int (count of AI calls)
  - `input_tokens`, `output_tokens`, `total_tokens`: int (token usage, summed)
  - `tool_results`: list of tool result dicts (for handler.py to add citations)
  - `reply`: str (the model's final answer)
- Write the **model_step** node:
  - Call `call_model(state["contents"], state["tools"])`
  - Append the result's `content` to the conversation
  - Add an `ai_step()` to the steps
  - Increment `ai_calls` by 1
  - Add the result's tokens to the running totals
  - If the result has `tool_calls`, leave `reply` as is; otherwise set `reply` to the result's `text`
  - Return the updated state fields
- Write the **tool_step** node:
  - For each tool call in the last AI response, call `call_tool(session, name, args, asker_id)` and time it
  - Add a `tool_step()` for each tool call
  - Add each tool's result to `tool_results` as `{"name": name, "data": result}`
  - Append a `tool_reply()` message to the conversation with all the tool results
  - Return the updated state fields
- Write the **routing function** after the model step:
  - If `state["ai_calls"] >= MAX_AI_CALLS`, return `END` (stop at the limit)
  - If the last content in the conversation has tool calls, return `"tools"` (go to tool step)
  - Otherwise return `END` (the model answered in words)
- Build the graph:
  - Create a `StateGraph` with the state schema
  - Add the two nodes: `"model"` and `"tools"`
  - Set `"model"` as the entry point
  - Add a conditional edge from `"model"` using the routing function
  - Add an edge from `"tools"` back to `"model"`
  - Compile the graph
- Initialize the state with the user's message, the tool list, and empty/zero values for the other fields
- Invoke the graph and return the final state (plucking the fields handler.py expects: `reply`, `steps`, `ai_calls`, token counts, and `tool_results`)

This is about 80-100 lines of code, including the state definition, the two step functions, the routing function, and the graph setup.

## Tests to run

1. **Locked test suite:** `uv run pytest tests/test_module3b.py` - all 7 tests must pass
2. **Manual tests through ask.py:**
   - `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001 from the handbook
   - `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033 (Karan's claim)
   - `uv run ask.py "Show me E012's claims" --as E017` - should be refused with no AI or tool call
3. **Code quality:** `uv run check.py` - all checks must pass (no syntax errors, imports work, functions are defined)

## What will not be done

- **No new test file:** The locked tests are sufficient; we won't add extra tests
- **No changes to other files:** `handler.py`, `model_tools.py`, `mcp_runtime.py`, and the locked test file stay unchanged
- **No conversation memory:** Each message is independent (the full build adds memory in a later module)
- **No follow-up questions:** The agent answers from tools or returns empty (handler.py turns that into "contact Finance team")
- **No allow-list configuration:** Every employee may only view their own data (a YAML allow-list is in the full build)
- **No optimization:** The agent runs every AI call sequentially; parallel tool calls come in a later module

## Expected outcome

After these changes:
- The guard refuses questions about other employees' claims before any AI call
- The agent loops between the model and tools, stopping after 4 AI calls
- The agent returns the answer with steps in order: AI call, tool call, AI call, tool call, AI call (answer)
- All tests pass
