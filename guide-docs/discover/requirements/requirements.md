# Module 3b: Requirements

## Goal
Add a guard and an agent to FinnacleDesk. The guard blocks questions about other employees' claims before any AI call. The agent loops between the model (which decides which tools to call) and tool execution, then returns the model's answer with the steps taken.

## Functional requirements

### FR1: Guard refuses other employees' IDs
The guard searches the message text for staff IDs matching the pattern: letter E (case-insensitive) followed by exactly three digits (for example E012, e012, E017). If the message contains any staff ID that is not the asker's own ID, the guard returns a refusal dict: `{"title": "Access denied", "reason": "You can only view your own information"}`. Otherwise it returns `None` and the message continues to the agent.

**How tested:** The locked test `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims", "show me e012's claims", and "What did E013 claim?" when the asker is E017. The test `test_the_guard_lets_through_no_id_or_the_askers_own` checks that messages with no ID, or only the asker's own ID, return `None`.

### FR2: Refused messages make no AI call and no tool call
When the guard refuses a message, `handler.py` returns immediately with a refusal step. The agent never runs, so no AI call happens and no tool call happens. This enforces the guardrail: nothing about another employee's claims ever reaches the model.

**How tested:** The locked test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017 through the full handler, counts the AI calls (must be 0), and checks that the steps list contains only `["refusal"]`.

### FR3: Agent loops between model and tools
The agent is a LangGraph `StateGraph` with two nodes: a model step and a tool step. The model step calls `call_model()` with the conversation so far and the MCP tool list. If the model asks for tools, the routing edge sends the work to the tool step; otherwise the edge ends the graph. The tool step calls each requested tool with `call_tool()`, appends the tool results to the conversation with `tool_reply()`, then the edge sends the work back to the model. This loop continues until the model answers in words or the limit is reached.

**How tested:** The locked test `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for `get_my_expense_claims` once, then answers. It checks that `result["ai_calls"] == 2` (one to request the tool, one to answer after seeing the tool's data) and that the tool ran (the result mentions EXP-0033).

### FR4: Agent stops after 4 AI calls
To prevent a confused model from looping forever and spending money, the agent counts AI calls and stops after `MAX_AI_CALLS = 4`. The routing edge checks the count before sending the work back to the model. If the limit is reached, the edge ends the graph. The agent returns whatever reply text the model gave so far (which may be empty if the model only asked for tools and never answered). `handler.py` turns an empty reply into "Please contact the Finance team."

**How tested:** The locked test `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times (never stops). It checks that the real AI call count is at most 4.

### FR5: Steps are returned in the order they happened
Each AI call adds an "ai" step to the state's `steps` list (using `ai_step()`), and each tool call adds a "tool" or "search" step (using `tool_step()`). The agent returns the steps in the order they were appended, so the student sees what happened: AI call 1, tool call 1, AI call 2, tool call 2, AI call 3 (the answer).

**How tested:** The locked test `test_the_steps_are_in_the_order_they_happened` checks that the step kinds are `["ai", "tool", "ai"]` for a one-tool, one-answer run.

### FR6: Usage is summed over all AI calls
The state tracks `input_tokens`, `output_tokens`, and `total_tokens` from every AI call's `usage_metadata`. The model step adds each call's tokens to the running totals. The agent returns these sums so LangSmith and the student can see the full cost.

**How tested:** The locked test `test_the_tokens_are_added_up` checks that after 2 AI calls (each with input=100, output=20, total=120 from the fake), the returned totals are `(200, 40, 240)`.

## Guardrails

### G1: The guard is code, not a prompt
The refusal logic is in Python code (a regex match and a comparison), not in the model's system prompt. A prompt can be talked out of a rule; code cannot. This guarantees that a question about another employee's claims never reaches the model.

**Enforced by:** The `refusal_for()` function uses `re.findall(r'\b[eE]\d{3}\b', text)` to find staff IDs, compares each to `asker_id.upper()`, and returns the refusal dict if any other ID is found. The model never sees the message text if the guard refuses it.

### G2: The 4-call limit is code, not a prompt
The agent's loop stops after 4 AI calls by checking `state["ai_calls"] >= MAX_AI_CALLS` in the routing function. The model's system prompt does not control this. Even if the model keeps asking for tools, the agent stops and returns.

**Enforced by:** The routing function after the model step returns `END` when `state["ai_calls"] >= MAX_AI_CALLS`, ending the graph. The model step increments `state["ai_calls"]` before each call, so the count is accurate.

## What will not be tested (out of scope)
- Conversation memory across messages (each message is independent in this module)
- Asking the employee clarifying questions (the agent answers from tools or says it cannot)
- An allow-list of which employees may ask about which other employees (every employee may only view their own data)
- Real token counts and seconds (the tests use a fake model with fixed usage)
- The MCP server's correctness (it is given and already works)
