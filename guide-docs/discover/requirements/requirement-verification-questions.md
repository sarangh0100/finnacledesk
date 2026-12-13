# Module 3b: Requirement verification questions

## 1. Staff ID pattern matching
The guard needs to find staff IDs in text. Staff IDs look like E012 or e012 (case-insensitive).

**Question:** Should the guard match only complete staff IDs with the exact pattern (letter E followed by exactly 3 digits), or also partial patterns like "E12" or "E1234"?

A. Match only the exact pattern: one letter E (case-insensitive) followed by exactly 3 digits (recommended - matches the examples and the employee data)
B. Match E followed by 2 or more digits
C. Match any letter followed by 3 digits
D. Other (please describe)

**Why A:** The employee data shows E012, E013, etc. (always 3 digits), and the examples in the prompt use E012 and e012.

[Answer]: A. Match only the exact pattern: one letter E (case-insensitive) followed by exactly 3 digits (recommended - matches the examples and the employee data)

---

## 2. Staff ID in context
A message might say "E012 submitted that claim" or "Show me E012's claims". Both name E012.

**Question:** Should the guard refuse any message that contains another employee's ID, regardless of context?

A. Yes, refuse any message containing another employee's ID (recommended - simpler, safer, and matches "a question about another employee's claims")
B. Only refuse if the ID appears with certain keywords like "show", "get", "claims"
C. Use natural language understanding to determine intent
D. Other (please describe)

**Why A:** The module says "a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model." A simple pattern match keeps the guardrail reliable.

[Answer]: A. Yes, refuse any message containing another employee's ID (recommended - simpler, safer, and matches "a question about another employee's claims")

---

## 3. Multiple staff IDs in one message
A message might say "Show me claims for E012 and E013".

**Question:** How should the guard handle a message that names multiple staff IDs?

A. Refuse if any of them is not the asker's ID (recommended - safest approach)
B. Allow if at least one is the asker's ID
C. Allow only if all IDs are the asker's
D. Other (please describe)

**Why A:** The guardrail's purpose is to prevent questions about other employees' claims. If even one other ID appears, the question involves another employee.

[Answer]: A. Refuse if any of them is not the asker's ID

---

## 4. The refusal message
When the guard refuses a message, it returns a dict with "title" and "reason".

**Question:** What should the refusal say?

A. Generic: "Access denied" / "You can only view your own information" (recommended - clear and professional)
B. Specific: "Cannot show E012's claims" / "You cannot view another employee's claims"
C. Educational: explain why the desk doesn't allow this
D. Other (please describe)

**Why A:** The employee understands the boundary without the desk repeating their input (which might have sensitive content).

[Answer]: A. Generic: "Access denied" / "You can only view your own information" (recommended - clear and professional)

---

## 5. Agent loop termination
The agent must stop after 4 AI calls to prevent runaway costs.

**Question:** When the agent reaches the 4-call limit, what should it return?

A. Return whatever reply text the model gave so far, even if empty (recommended - shows the work done and lets the student see the agent stopped)
B. Return a fallback message like "I couldn't complete this request"
C. Raise an exception
D. Other (please describe)

**Why A:** The test expects `result["reply"]` to exist and `result["ai_calls"] <= 4`. Returning the model's text (even if empty) with the steps shows what happened.

[Answer]: A. Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'.

---

## 6. LangGraph state structure
The agent needs to track the conversation, the steps taken, token counts, and tool results as it loops.

**Question:** What fields should the state dict hold?

A. `contents` (conversation), `tools` (MCP tool list), `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`, `reply` (recommended - covers all return fields and what the model and tool steps need)
B. Only `contents`, `steps`, and `reply`
C. A custom TypedDict with strict types for each field
D. Other (please describe)

**Why A:** The return dict needs `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results`. The model and tool steps need `contents` (the conversation) and `tools` (to pass to `call_model`).

[Answer]: A. `contents` (conversation), `tools` (MCP tool list), `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`, `reply`

---

## Assumptions

1. **Staff IDs are always uppercase in employee data but users may type lowercase:** The guard will match case-insensitively (E012 or e012).

2. **The asker's ID is already validated:** `handler.py` checks the asker exists before calling the guard, so `asker_id` is a real employee ID.

3. **The agent uses the helpers in model_tools.py as given:** `list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, and `tool_step()`. The agent doesn't reimplement them.

4. **LangGraph's routing edges use a function that returns the next node's name:** The edge after the model step returns "tools" to go to the tool step, or END to finish.

5. **State changes in edges are ignored by LangGraph:** Only the nodes (steps) modify state. The routing function only reads state to decide where to go.

6. **The conversation starts with the user's message:** The first Content object is `role="user"` with the employee's text. The model's replies and tool results are appended as the loop runs.
