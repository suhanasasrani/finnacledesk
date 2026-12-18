# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` - Add the call_gemini() implementation

**Current state:** The function body contains only `raise NotImplementedError("Module 1: fill in call_gemini()")`.

**Changes needed:**
- Replace the NotImplementedError with working code
- Create a Gemini client using the API key from environment
- Wrap the generate_content call with tenacity retry decorator
- Measure total duration from start to finish
- Extract token counts from response.usage_metadata
- Return dict with reply, usage_metadata, and duration
- Raise GeminiAPIError if all retries fail

**Lines affected:** Approximately lines 32-44 (the function body only; the decorator and signature stay unchanged)

## Tests to Run

### Automated tests (already exist)

1. **`tests/test_module1.py`** - Run with `uv run pytest tests/test_module1.py`
   - `test_it_returns_the_answer` - Checks reply text is returned
   - `test_it_returns_the_real_token_counts` - Checks token counts match response
   - `test_it_sends_the_question_and_the_instruction` - Checks model, contents, and config
   - `test_it_reports_how_long_the_call_took` - Checks duration is numeric and >= 0
   - `test_a_failure_is_retried` - Checks one failure leads to retry
   - `test_it_gives_up_after_three_attempts` - Checks exactly 3 attempts before error
   - `test_live_gemini_answers` - (skipped unless RUN_LIVE=1) Calls real Gemini API

2. **`check.py`** - Run with `uv run check.py`
   - Validates .env settings exist
   - Tests GET / returns chat page
   - Tests GET /api/employees returns staff list
   - Tests POST /api/chat returns reply, steps, usage
   - Tests Gemini API responds to test question
   - Verifies LangSmith tracing configured
   - Tests handler.handle() returns a reply

### Manual verification

3. **CLI test** - Run with `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Should print JSON response with reply text
   - Should show usage with input_tokens, output_tokens, total_tokens all > 0
   - Should show steps with ai call and duration

## What This Plan Does NOT Include

- **No changes to other files:** The handler, main server, ask.py, check.py, and UI files remain unchanged
- **No changes to tests:** The locked test file `tests/test_module1.py` is not modified
- **No new dependencies:** All required libraries (google-genai, tenacity, langsmith) are already in pyproject.toml
- **No .env changes:** The environment file already has GEMINI_API_KEY and LANGSMITH_API_KEY
- **No logging additions:** While the logger is available, no specific log messages are required
- **No configuration files:** No new config files or settings needed

## Implementation Order

1. **Add retry decorator** to the function (before the existing @traceable)
2. **Measure start time** at the beginning of the function
3. **Create Gemini client** with API key from environment
4. **Call generate_content** with model, contents, and config
5. **Extract response data** (text and token counts)
6. **Calculate duration** (end time minus start time)
7. **Build and return** the result dictionary
8. **Handle all-retries-failed case** by raising GeminiAPIError

The retry logic (tenacity decorator) wraps the entire attempt, so if any exception happens, tenacity automatically retries up to 3 times with exponential backoff before giving up.
