# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini API and return the answer with accurate token counts and timing. The function must handle transient failures gracefully through retries and report costs accurately for LangSmith tracking.

## Functional Requirements

### FR1: Gemini API Call
The function must call Google's Gemini API using:
- `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create the client
- `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the predefined "gemini-3.5-flash-lite")
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies the model, contents, and config are passed correctly.

### FR2: Return Structure
The function must return a dict with three keys:
- `reply`: the answer text from Gemini (empty string `""` if the response has no text)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens` read from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`). Missing counts default to 0.
- `duration`: the total seconds elapsed (float or int), including all retry attempts and waits

**Test:** `test_it_returns_the_answer()`, `test_it_returns_the_real_token_counts()`, and `test_it_reports_how_long_the_call_took()` verify the structure and values.

### FR3: Retry with Exponential Backoff
If the API call raises any exception, retry up to 3 attempts total with exponential backoff:
- Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- This means: 1st attempt, wait ~1s, 2nd attempt, wait ~2s, 3rd attempt
- After 3 failures, raise `GeminiAPIError` with a short generic message like "Gemini API failed after 3 attempts"

**Test:** `test_a_failure_is_retried()` verifies a single failure is retried, and `test_it_gives_up_after_three_attempts()` verifies exactly 3 attempts are made before raising the error.

### FR4: Token Count Accuracy
Never estimate or invent token counts. Always read them from `response.usage_metadata`. These numbers determine the cost shown in LangSmith traces.

**Test:** `test_it_returns_the_real_token_counts()` explicitly checks that counts come from the response, not made-up values.

## Guardrails

### G1: API Key Security
The API key must only be read from the environment variable `GEMINI_API_KEY` (via `os.getenv()`). The key must never be:
- Printed to stdout or stderr
- Written to any file
- Logged to any logging system

**How enforced:** The function uses `os.getenv()` only. No print, log, or file write statements touch the key variable. The finish checklist includes a grep check on staged files to ensure no keys are accidentally committed.

**Test:** Manual verification during code review and the key check at Finish stage.

### G2: Preserve LangSmith Integration
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. It sends trace data to LangSmith, including the model name and token counts from the returned dict.

**How enforced:** Code review ensures the decorator line is not modified.

**Test:** `test_live_gemini_answers()` (when run with RUN_LIVE=1) verifies tokens appear in the response.

### G3: No Changes to Given Files
The following files must not be modified:
- `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`
- `tests/test_module1.py` (locked test file)
- The imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` line in `gemini_client.py`

**How enforced:** Code review and execution plan specify only `call_gemini()` body changes.

**Test:** Visual diff review before commit.

## Test Strategy

1. **Unit tests with fake client:** Tests 1-6 in `test_module1.py` use a `FakeClient` that simulates Gemini's behavior without needing an API key. They verify correct parameters, token extraction, retries, and error handling.

2. **Live API test:** `test_live_gemini_answers()` (skipped by default, runs with RUN_LIVE=1) calls the real Gemini API to verify end-to-end functionality.

3. **Integration test via CLI:** `uv run ask.py "What is FinnacleDesk?" --as E012` tests the full path: CLI → handler → call_gemini → Gemini API → response with token counts.

4. **System validation:** `uv run check.py` runs 7 checks including Gemini API, handler function, and endpoints.

## Success Criteria

The implementation is complete when:
1. All unit tests pass: `uv run pytest tests/test_module1.py` shows "passed" (live test skipped)
2. CLI test shows real response: `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with token counts > 0
3. All system checks pass: `uv run check.py` shows 7/7 PASS
