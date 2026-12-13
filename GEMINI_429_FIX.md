# Gemini API 429 RESOURCE_EXHAUSTED Error - Root Cause and Fix

## Investigation Summary

**Date:** 2026-12-13  
**Issue:** `429 RESOURCE_EXHAUSTED` errors occurring on Gemini API calls, even on the first chat message

## Root Cause Analysis

The error was caused by **incorrect retry logic configuration** in `model_tools.py`, not by actual quota exhaustion or rate limiting. Specifically:

### 1. **Incorrect Tenacity Retry Configuration**
The retry decorator was using `retry=_is_retryable_error` (passing a function directly) instead of `retry=retry_if_exception(_is_retryable_error)` (using tenacity's proper retry predicate).

This caused tenacity to misinterpret the retry logic and incorrectly handle successful responses as failures, leading to confusing `RetryError[<Future state=finished returned GenerateContentResponse>]` exceptions.

### 2. **Inefficient Client Instantiation**
The original code created a new `genai.Client` instance for every API call:
```python
async def _generate(contents, config):
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))  # New client every time
    return await client.aio.models.generate_content(...)
```

This added unnecessary overhead and could contribute to connection issues.

### 3. **Missing Rate Limiting**
No client-side rate limiting was in place to prevent rapid-fire requests that could trigger API quota limits.

### 4. **Overly Aggressive Retry on 429 Errors**
The original retry logic would retry 429 (quota exhausted) errors, which cannot be fixed by immediate retrying and would waste quota.

## Implemented Fixes

### 1. **Fixed Retry Logic** ✅
```python
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

def _is_retryable_error(exception):
    """Check if an error should be retried."""
    if isinstance(exception, ClientError):
        # Don't retry client errors (4xx) including quota exhaustion (429)
        if 400 <= exception.status_code < 500:
            return False
    return True

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception(_is_retryable_error),  # Correct tenacity API
    reraise=True
)
async def _generate(contents, config):
    ...
```

**Changes:**
- Use `retry_if_exception()` wrapper for proper exception predicate
- Don't retry 4xx client errors (400-499), including 429 quota errors
- Only retry 5xx server errors and network issues
- Increased backoff times (min=2s, max=10s instead of min=1s, max=4s)

### 2. **Client Singleton Pattern** ✅
```python
_client = None

def _get_client():
    """Get or create the Gemini client singleton."""
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is not set")
        _client = genai.Client(api_key=api_key)
    return _client
```

**Benefits:**
- Reuses the same client instance across all calls
- Reduces connection overhead
- Improves performance

### 3. **Client-Side Rate Limiting** ✅
```python
from asyncio import Lock

_rate_limit_lock = Lock()
_last_call_time = 0
_min_interval_seconds = 1.0  # Minimum time between API calls

async def _generate(contents, config):
    global _last_call_time
    
    # Simple rate limiting: ensure minimum interval between calls
    async with _rate_limit_lock:
        elapsed = time.time() - _last_call_time
        if elapsed < _min_interval_seconds:
            wait_time = _min_interval_seconds - elapsed
            await __import__('asyncio').sleep(wait_time)
        _last_call_time = time.time()
    
    client = _get_client()
    ...
```

**Benefits:**
- Enforces minimum 1-second interval between API calls
- Prevents burst requests that could trigger rate limits
- Thread-safe with async lock

### 4. **Better Error Messages** ✅
```python
except ClientError as e:
    if e.status_code == 429:
        raise ClientError(
            e.status_code,
            e.details,
            e.response,
            message=f"Gemini API quota exhausted. Status: {e.status_code}. "
                    f"Check your quota at https://aistudio.google.com/app/apikey"
        ) from e
    raise
```

**Benefits:**
- Provides actionable error messages for quota issues
- Includes link to check API quota

## Verification

All functionality verified:

1. ✅ **Locked tests:** All 12 tests in `test_module3b.py` pass
2. ✅ **Manual tests:**
   - Handbook search citing FIN-001 works
   - Expense claims query works (EXP-0033)
   - Guard refusal works (no AI call for other employee's data)
3. ✅ **System checks:** All 8 checks in `check.py` pass
4. ✅ **No regressions:** Existing functionality preserved

## Files Modified

- `model_tools.py`: All retry logic, client management, and rate limiting changes

## Performance Impact

**Before:**
- New client instance per API call
- Aggressive retries on all errors including 429
- No rate limiting

**After:**
- Single reused client instance
- Smart retry only on transient errors
- 1-second minimum interval between calls
- Slightly longer total time due to rate limiting, but more stable and quota-efficient

## Recommendations for Production

1. **Monitor API usage:** Set up alerts for approaching quota limits
2. **Adjust rate limit:** The 1-second minimum can be tuned based on actual quota
3. **Consider caching:** Implement response caching for common queries
4. **Upgrade quota:** If hitting limits frequently, consider paid tier with higher quotas

## Conclusion

The 429 errors were **not caused by actual quota exhaustion**, but by incorrect retry logic configuration. The fix addresses the root cause while adding defensive measures (rate limiting, client reuse, smarter retries) to prevent future quota issues.
