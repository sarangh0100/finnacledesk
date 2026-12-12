# Test Report - Module 1

## Unit Tests
**Command:** `uv run pytest tests/test_module1.py`

**Result:**
```
......s                                                                  [100%]
6 passed, 1 skipped in 4.43s
```

All 6 unit tests passed. The 7th test (`test_live_gemini_answers`) is marked as "live" and skipped by default (requires RUN_LIVE=1 to run with real API).

**Tests verified:**
- ✅ Returns the answer text from Gemini
- ✅ Returns real token counts (input, output, total) from response metadata
- ✅ Sends correct model, contents, and system instruction config
- ✅ Reports duration of the call
- ✅ Retries on failure (1 failure + 1 success = 2 calls)
- ✅ Gives up after 3 attempts and raises GeminiAPIError

## CLI Integration Test
**Command:** `uv run python ask.py "What is FinnacleDesk?" --as E012`

**Result:**
```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I am here to help you with HR, IT, and internal support queries. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 3.75,
      "tokens": 81
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 37,
    "total_tokens": 81,
    "seconds": 3.75
  }
}
```

✅ Real reply received from Gemini
✅ Token counts are real and > 0 (44 input, 37 output, 81 total)
✅ Duration tracked (3.75 seconds)

## System Validation
**Command:** `uv run python check.py`

**Result:**
```
============================================================
FinnacleDesk Module 1 - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
============================================================
Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All 7 system checks passed:
- ✅ Environment settings configured
- ✅ Chat page loads
- ✅ Employees API works
- ✅ Chat API endpoint works
- ✅ Gemini API responds
- ✅ LangSmith tracing enabled
- ✅ Handler function works

## Chat Endpoint Integration Test
**Method:** POST to `http://127.0.0.1:8000/api/chat`

**Server logs:**
```
2026-12-12 13:09:39,728 - handler - INFO - Handling message from Rohan Gupta (E012)
2026-12-12 13:09:40,119 - google_genai.models - INFO - AFC is enabled with max remote calls: 10.
2026-12-12 13:09:41,414 - httpx2 - INFO - HTTP Request: POST https://generativelanguage.googleapis.com/v1/models/gemini-3.5-flash-lite:generateContent "HTTP/1.1 200 OK"
2026-12-12 13:09:41,423 - handler - INFO - Successfully generated reply: 65 tokens
2026-12-12 13:09:41,423 - main - INFO - Chat request processed for Rohan Gupta
INFO:     127.0.0.1:56725 - "POST /api/chat HTTP/1.1" 200 OK
```

✅ Full integration path works: server → handler → call_gemini → Gemini API → response
✅ Response returned with 200 OK status
✅ Token count tracked (65 tokens)

## Summary
All tests pass. The `call_gemini()` function successfully:
- Calls Google's Gemini API with correct parameters
- Extracts real token counts from response metadata
- Tracks duration including retry waits
- Retries failures up to 3 attempts with exponential backoff
- Raises GeminiAPIError after exhausting retries
- Integrates correctly with handler, CLI, and web endpoints
