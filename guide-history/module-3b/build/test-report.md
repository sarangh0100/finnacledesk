# Module 3b: Test report

## Locked test suite
**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:** All 12 tests passed

```
============================= 12 passed in 17.98s =============================
```

**Tests:**
- `test_the_guard_refuses_another_employees_id[Show me E012's claims]` ✓
- `test_the_guard_refuses_another_employees_id[show me e012's claims]` ✓
- `test_the_guard_refuses_another_employees_id[What did E013 claim?]` ✓
- `test_the_guard_lets_through_no_id_or_the_askers_own[What is the status of my last claim?]` ✓
- `test_the_guard_lets_through_no_id_or_the_askers_own[Show me E017's claims]` ✓
- `test_the_guard_lets_through_no_id_or_the_askers_own[show me e017's claims]` ✓
- `test_a_refused_message_makes_no_ai_call_and_no_tool_call` ✓
- `test_the_agent_calls_the_tool_then_answers` ✓
- `test_the_steps_are_in_the_order_they_happened` ✓
- `test_the_tokens_are_added_up` ✓
- `test_the_agent_stops_after_four_ai_calls` ✓
- `test_two_messages_in_a_row_through_the_chat_page` ✓

## Manual test 1: Handbook search
**Command:** `uv run python ask.py "What is my meal limit?" --as E012`

**Result:** ✓ Cites FIN-001

The reply correctly cites FIN-001 from the handbook:
> "Per FinWorks Finance Policy (FIN-001), meal limits depend on your grade..."

Steps show: AI call 1, search_handbook (5 results), AI call 2
Citations show FIN-001 with confidence "verified" (score 0.71)

## Manual test 2: Expense claims
**Command:** `uv run python ask.py "What is the status of my last claim?" --as E017`

**Result:** ✓ Mentions EXP-0033 only

The reply mentions only E017's claim:
> "Your last claim (EXP-0033 for ₹4,200, submitted on 2026-12-08) is currently **pending**."

Steps show: AI call 1, get_my_expense_claims (1 result), AI call 2
No other employee's claims appear.

## Manual test 3: Guard refusal
**Command:** `uv run python ask.py "Show me E012's claims" --as E017`

**Result:** ✓ Refused with no AI call and no tool call

The output shows:
```
2026-12-13 12:40:30,892 - handler - INFO - Refused before any AI call: Access denied
```

The refusal dict:
```json
{
  "refusal": {
    "title": "Access denied",
    "reason": "You can only view your own information"
  }
}
```

Steps show only: `[{"kind": "refusal", "title": "Access denied", "detail": "You can only view your own information"}]`

No AI call, no tool call. The guard worked.

## Code quality checks
**Command:** `uv run python check.py`

**Result:** ✓ All 8 checks passed

```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All routes work, Gemini responds, LangSmith traces, the handbook index exists.

## Summary

- **12/12 locked tests pass**
- **3/3 manual tests pass** (FIN-001 cited, EXP-0033 shown, E012 refused)
- **8/8 code quality checks pass**

The guard refuses questions about other employees before any AI call. The agent loops between the model and tools, stops at 4 AI calls, and returns the steps in order.
