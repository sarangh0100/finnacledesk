# Requirement Verification Questions - Module 1

Please answer each question by filling in the `[Answer]:` line. Choose from options A-D or write "Other" with a description.

---

## Question 1: Empty response handling
When Gemini returns a response but the text field is empty or missing, what should `call_gemini()` return?

**Options:**
- A. Return an empty string `""` for the reply field (recommended)
- B. Raise a `GeminiAPIError`
- C. Retry the call as if it failed
- D. Return `None` for the reply field

**Recommendation:** A - Return an empty string, because an empty answer is still a valid response from Gemini's perspective (it successfully processed the request). The handler can decide how to present this to the user.

[Answer]:  A - Return an empty string, because an empty answer is still a valid response from Gemini's perspective (it successfully processed the request). The handler can decide how to present this to the user.

---

## Question 2: Retry behavior
Which types of errors should trigger a retry?

**Options:**
- A. All exceptions from the Gemini call (recommended)
- B. Only network/HTTP errors (503, timeout, connection errors)
- C. Only specific errors like "model overloaded" or rate limits
- D. No retries - fail immediately on any error

**Recommendation:** A - Retry all exceptions, because transient failures can have many forms (network issues, rate limits, temporary service problems). The exponential backoff handles all of them gracefully.

[Answer]: A - Retry all exceptions, because transient failures can have many forms (network issues, rate limits, temporary service problems). The exponential backoff handles all of them gracefully.

---

## Question 3: Duration tracking
Should the duration include retry waits, or only the actual API call time?

**Options:**
- A. Include everything: all attempts plus wait times between them (recommended)
- B. Only the final successful call's time
- C. Sum of all attempt times, excluding waits
- D. Average time per attempt

**Recommendation:** A - Include everything, because from the user's perspective that's the real wall-clock time they waited for an answer. It's also useful for debugging slow responses.

[Answer]:  A - Include everything, because from the user's perspective that's the real wall-clock time they waited for an answer. It's also useful for debugging slow responses.

---

## Question 4: Error message content
When all 3 attempts fail, what should the `GeminiAPIError` message contain?

**Options:**
- A. A generic message like "Gemini API failed after 3 attempts" (recommended)
- B. The full error details from the last failure
- C. A list of all error messages from all attempts
- D. Just "API error" with no details

**Recommendation:** A - A short generic message, because `handler.py` already converts this to a user-friendly message. The specific error details will be in logs if debugging is needed.

[Answer]: A - A short generic message, because `handler.py` already converts this to a user-friendly message. The specific error details will be in logs if debugging is needed.

---

## Question 5: Token count validation
What should happen if the response's `usage_metadata` is missing or incomplete?

**Options:**
- A. Set missing counts to 0 (recommended)
- B. Raise a `GeminiAPIError`
- C. Estimate the token counts from the text length
- D. Retry the call

**Recommendation:** A - Set missing counts to 0, because this is an unexpected but non-fatal issue. Zero tokens will be obvious in logs and the LangSmith trace, while still allowing the reply to reach the user.

[Answer]: A - Set missing counts to 0, because this is an unexpected but non-fatal issue. Zero tokens will be obvious in logs and the LangSmith trace, while still allowing the reply to reach the user.

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The `@traceable` decorator** expects a dict with a `usage_metadata` key containing input/output/total token counts, which LangSmith uses for cost tracking.

2. **The tenacity library** is already installed and imported, and handles the retry logic including waits between attempts.

3. **Environment variables** are already loaded via `load_dotenv()` at the top of `gemini_client.py`, so `os.getenv()` will work.

4. **The API key** is valid and present in `.env` (this is verified by `check.py` before the module runs).

5. **The model name** (`gemini-3.5-flash-lite`) is correct and available through Google's Gemini API.

Please review these questions and let me know your answers.
