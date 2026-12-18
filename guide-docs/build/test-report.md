# Test Report - Module 1: The Gemini Call

## Unit Tests (tests/test_module1.py)

Command run: `.\.venv\Scripts\python.exe -m pytest tests/test_module1.py`

**Result:**
```
......s                                                                  [100%]
6 passed, 1 skipped in 4.80s
```

**Tests passed:**
- `test_it_returns_the_answer` - Verifies reply text is returned from Gemini
- `test_it_returns_the_real_token_counts` - Verifies token counts (input: 12, output: 5, total: 17) match response exactly
- `test_it_sends_the_question_and_the_instruction` - Verifies model name, contents, and system_instruction config are correct
- `test_it_reports_how_long_the_call_took` - Verifies duration is numeric and >= 0
- `test_a_failure_is_retried` - Verifies that after one failure, a second attempt succeeds (2 total calls)
- `test_it_gives_up_after_three_attempts` - Verifies exactly 3 attempts are made before raising GeminiAPIError

**Test skipped:**
- `test_live_gemini_answers` - Live API test, skipped unless RUN_LIVE=1

## CLI Test (ask.py)

Command run: `.\.venv\Scripts\python.exe ask.py "What is FinnacleDesk?" --as E012`

**Result:**
```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I am here to help you with HR, IT, and internal support queries. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 3.0,
      "tokens": 81
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 37,
    "total_tokens": 81,
    "seconds": 3.0
  }
}
```

**Verification:**
- ✅ Reply text received: "I am FinnacleDesk..."
- ✅ input_tokens: 44 (> 0, real value from Gemini)
- ✅ output_tokens: 37 (> 0, real value from Gemini)
- ✅ total_tokens: 81 (> 0, real value from Gemini)
- ✅ Duration: 3.0 seconds

## Setup Verification (check.py)

Command run: `.\.venv\Scripts\python.exe check.py`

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

**All 7 checks passed:**
1. Environment settings exist (.env has all required keys)
2. Chat page loads (GET /)
3. Employees endpoint works (GET /api/employees)
4. Chat endpoint works (POST /api/chat returns reply, steps, usage)
5. Gemini API responds to test question
6. LangSmith tracing is configured
7. Handler function returns a reply

## Summary

All tests pass successfully:
- **Unit tests:** 6 passed, 1 skipped (live test)
- **CLI test:** Returns reply with real token counts (44 input, 37 output, 81 total)
- **Setup verification:** 7/7 checks passed

The `call_gemini()` function correctly:
- Calls Gemini with the right model, message, and system instruction
- Retries up to 3 times with exponential backoff when errors occur
- Returns real token counts from Gemini's response metadata (never estimated)
- Measures total duration including all retries and waits
- Raises GeminiAPIError after 3 failed attempts
- Preserves the @traceable decorator for LangSmith cost tracking
