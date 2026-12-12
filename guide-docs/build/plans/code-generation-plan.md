# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Add retry decorator to `call_gemini()`
- [x] Import `retry` from tenacity at the top (already imported, verify it's there)
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator above the function body (below the existing `@traceable` line)
- [x] This handles automatic retries with exponential backoff: 1st attempt, wait ~1s, 2nd attempt, wait ~2s, 3rd attempt

**Why:** The retry decorator automatically catches exceptions and retries the function. If all 3 attempts fail, it raises the last exception, which we'll catch and convert to `GeminiAPIError`.

### Step 2: Track start time
- [x] At the beginning of the function body, capture `start_time = time.time()`

**Why:** We need to measure the total wall-clock time, including all retries and waits between them.

### Step 3: Wrap the API call in try-except for final error handling
- [x] Add a `try:` block to contain the API call logic
- [x] Add an `except Exception as e:` block at the end to catch when all retries are exhausted
- [x] In the except block, raise `GeminiAPIError` with message: `"Gemini API failed after 3 attempts"`

**Why:** After tenacity exhausts retries, it re-raises the last exception. We catch it and convert to our custom `GeminiAPIError` that the handler knows how to present to users.

### Step 4: Create Gemini client
- [x] Inside the try block: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`

**Why:** This creates the authenticated client using the key from the environment variable (never hardcoded).

### Step 5: Call generate_content
- [x] Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`

**Why:** This sends the user's question with the system instruction to Gemini's model. The structure matches what the tests expect.

### Step 6: Extract the reply text
- [x] Get the text: `reply_text = getattr(response, "text", "")`
- [x] This safely extracts the text field, defaulting to empty string if missing

**Why:** Using `getattr()` with a default prevents crashes if Gemini returns an unexpected response structure.

### Step 7: Extract token counts from usage_metadata
- [x] Get the usage object: `usage = getattr(response, "usage_metadata", None)`
- [x] Extract counts with safe defaults:
  - `input_tokens = getattr(usage, "prompt_token_count", 0) if usage else 0`
  - `output_tokens = getattr(usage, "candidates_token_count", 0) if usage else 0`
  - `total_tokens = getattr(usage, "total_token_count", 0) if usage else 0`

**Why:** The tests require these exact field names. Using `getattr()` with 0 defaults ensures we never invent counts, and missing counts show as 0 in LangSmith (making the problem visible).

### Step 8: Calculate duration
- [x] `duration = time.time() - start_time`

**Why:** This captures the full elapsed time from when the function started, including all retry waits.

### Step 9: Return the structured dict
- [x] Return:
```python
{
    "reply": reply_text,
    "usage_metadata": {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens
    },
    "duration": duration
}
```

**Why:** This exact structure is what the handler expects, and what the `@traceable` decorator sends to LangSmith for cost tracking.

### Step 10: Run unit tests
- [x] Execute: `uv run pytest tests/test_module1.py`
- [x] Verify all 6 tests pass (live test skipped)
- [x] Review any failures and fix

### Step 11: Run CLI integration test
- [x] Execute: `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify JSON output has `reply`, `steps`, and `usage` with real token counts > 0
- [x] If fails, debug and fix

### Step 12: Run system validation
- [x] Execute: `uv run check.py`
- [x] Verify all 7 checks pass
- [x] If any fail, debug and fix

### Step 13: Test the chat endpoint directly
- [x] Use curl or Python to POST to `http://127.0.0.1:8000/api/chat` with test message
- [x] Verify response has reply, steps, and usage
- [x] This confirms the full integration: server → handler → call_gemini → Gemini API

## Expected Code Structure

The function body will look approximately like this:

```python
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def call_gemini(message_text: str, system_instruction: str) -> dict:
    start_time = time.time()
    
    try:
        # Create client and call API
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        config = types.GenerateContentConfig(system_instruction=system_instruction)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=config
        )
        
        # Extract response data with safe defaults
        reply_text = getattr(response, "text", "")
        usage = getattr(response, "usage_metadata", None)
        
        input_tokens = getattr(usage, "prompt_token_count", 0) if usage else 0
        output_tokens = getattr(usage, "candidates_token_count", 0) if usage else 0
        total_tokens = getattr(usage, "total_token_count", 0) if usage else 0
        
        duration = time.time() - start_time
        
        return {
            "reply": reply_text,
            "usage_metadata": {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens
            },
            "duration": duration
        }
    
    except Exception as e:
        raise GeminiAPIError("Gemini API failed after 3 attempts")
```

## Verification Checklist
After implementation, verify:
- [ ] The `@traceable` decorator is still on the line above `@retry` (not removed or moved)
- [ ] No API key is printed, logged, or written to files
- [ ] Token counts come from `response.usage_metadata`, not estimated
- [ ] Duration includes all retry waits
- [ ] All imports at the top of the file are unchanged
- [ ] `MODEL_NAME` and `GeminiAPIError` are unchanged
