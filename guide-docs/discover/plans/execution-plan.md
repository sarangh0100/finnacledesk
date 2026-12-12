# Execution Plan - Module 1

## Overview
This module requires filling in the body of one function: `call_gemini()` in `gemini_client.py`. No new files are needed. All other files remain unchanged.

## Files to Modify

### 1. `gemini_client.py`
**What changes:** Replace the `raise NotImplementedError(...)` line in the `call_gemini()` function body with the implementation.

**What stays the same:**
- All imports at the top
- `MODEL_NAME = "gemini-3.5-flash-lite"`
- `GeminiAPIError` exception class
- The `@traceable` decorator line above `call_gemini()`
- The function signature: `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- The docstring

**Implementation approach:**
1. Add `@retry` decorator from tenacity above the function (but below `@traceable`)
2. Track start time for duration calculation
3. Create Gemini client with API key from environment
4. Call `generate_content()` with the required parameters
5. Extract text and token counts from response (with safe defaults for missing fields)
6. Calculate duration
7. Return the structured dict
8. If all retries fail, raise `GeminiAPIError`

## Files That Will NOT Change
- `handler.py` - already handles the response structure we return
- `main.py` - server routes are complete
- `ask.py` - CLI tool is complete
- `check.py` - validation script is complete
- `ui/` - frontend is complete
- `tests/test_module1.py` - locked test file (we may add our own test file, but this one stays as-is)
- `pyproject.toml` - dependencies are already correct

## Tests to Run

### Unit Tests
```bash
uv run pytest tests/test_module1.py
```
Expected: All 6 tests pass (the 7th test marked "live" is skipped by default)

### CLI Integration Test
```bash
uv run ask.py "What is FinnacleDesk?" --as E012
```
Expected: JSON output with `reply`, `steps`, and `usage` showing real token counts > 0

### System Validation
```bash
uv run check.py
```
Expected: All 7 checks pass

## What We Will NOT Do
- No changes to the handler logic (it already works with our return structure)
- No changes to the server or UI (they already display token counts correctly)
- No new dependencies (tenacity, google-genai, etc. are already in pyproject.toml)
- No configuration changes (the .env file already has the keys)
- No additional features beyond the basic call (history, images, etc. are for future modules)

## Work Units

This is a single unit of work:
1. **Implement `call_gemini()` function body** (approximately 20-25 lines of code)
   - Set up retry decorator
   - Track timing
   - Create client and call API
   - Extract and structure response data
   - Handle errors after retries exhausted
