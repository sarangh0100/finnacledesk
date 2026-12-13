# Module 3b: Code generation plan

## Step 1: Fill in guard.refusal_for()
- [x] Import `re` at the top of `guard.py`
- [x] Find all staff IDs in the text using `re.findall(r'\b[eE]\d{3}\b', text)`
- [x] Convert the asker_id to uppercase for comparison
- [x] Loop through each found ID, convert to uppercase, and check if it differs from asker_id
- [x] If any other employee's ID is found, return `{"title": "Access denied", "reason": "You can only view your own information"}`
- [x] If no other IDs found (message has no ID or only the asker's), return `None`

## Step 2: Import dependencies in agent.py
- [x] Import from `langgraph.graph`: `StateGraph`, `END`
- [x] Import from `typing`: `Annotated`
- [x] Import from `operator`: `add`
- [x] Import from `google.genai`: `types`
- [x] Import `time` for timing tool calls
- [x] Import the model_tools helpers: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

## Step 3: Define the state schema
- [x] Create a TypedDict-style dict (or just use dict annotations) with these fields:
  - `contents`: list (the Gemini conversation)
  - `tools`: list (MCP tool schemas)
  - `steps`: list (what happened, for display)
  - `ai_calls`: Annotated[int, add] (count, accumulates)
  - `input_tokens`: Annotated[int, add] (accumulates)
  - `output_tokens`: Annotated[int, add] (accumulates)
  - `total_tokens`: Annotated[int, add] (accumulates)
  - `tool_results`: list (for citations)
  - `reply`: str (final answer text)

## Step 4: Write the model_step function
- [x] Define `async def model_step(state)` that accepts the state dict
- [x] Call `await call_model(state["contents"], state["tools"])` and store the result
- [x] Append `result["content"]` to `state["contents"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Add the result's input_tokens, output_tokens, and total_tokens to the state's running totals
- [x] If `result["tool_calls"]` is not empty, leave `reply` unchanged; else set `state["reply"] = result["text"]`
- [x] Return a dict with the updated fields (contents, ai_calls, steps, tokens, reply)

## Step 5: Write the tool_step function
- [x] Define `async def tool_step(state)` that accepts the state dict
- [x] Get the last content from `state["contents"]` (the model's most recent response)
- [x] Extract the tool calls from that content's parts
- [x] For each tool call:
  - [x] Record the start time with `time.time()`
  - [x] Call `await call_tool(session, call.name, call.args, asker_id)` (need session and asker_id from closure or state)
  - [x] Record the end time and calculate seconds
  - [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
  - [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]`
- [x] Create the tool reply message with `tool_reply(calls_and_results)` where calls_and_results is a list of (call, result) tuples
- [x] Append that message to `state["contents"]`
- [x] Return a dict with the updated fields (contents, steps, tool_results)

## Step 6: Write the routing function
- [x] Define `def route_after_model(state)` that accepts the state dict
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: if so, return `END`
- [x] Get the last content from `state["contents"]`
- [x] Check if it has any tool calls (look at its parts for function_call)
- [x] If tool calls exist, return `"tools"`; otherwise return `END`

## Step 7: Build the LangGraph StateGraph
- [x] Create `graph = StateGraph(state_schema)` with the state schema
- [x] Add the model node: `graph.add_node("model", model_step)`
- [x] Add the tool node: `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

## Step 8: Initialize state and invoke the graph
- [x] Get the MCP tool list: `tools = await list_tools(session)`
- [x] Create the initial user message: `types.Content(role="user", parts=[types.Part(text=text)])`
- [x] Build the initial state dict with:
  - contents: [user_message]
  - tools: tools
  - steps: []
  - ai_calls: 0
  - input_tokens, output_tokens, total_tokens: 0
  - tool_results: []
  - reply: ""
- [x] Invoke the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict plucking the fields handler.py expects: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Step 9: Handle session and asker_id in tool_step
- [x] Realize that `session` and `asker_id` are parameters to `answer()` but `tool_step` is called by LangGraph with only `state`
- [x] Store `session` and `asker_id` in the state dict (add them to the state schema and initial state)
- [x] In `tool_step`, read them from `state["session"]` and `state["asker_id"]`

## Step 10: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py` - all tests must pass
- [x] Run the manual tests through ask.py
- [x] Run `uv run check.py` - all checks must pass
- [x] Fix any failures and re-run
