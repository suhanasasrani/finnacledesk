# Requirements - Module 1: The Gemini Call

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send employee questions to Gemini and get back answers with accurate token counts. The function must handle temporary failures by retrying, and must report the real cost of each call for LangSmith tracing.

## Functional Requirements

### FR1: Send question to Gemini and return the answer

The function creates a Gemini client using the API key from the environment variable `GEMINI_API_KEY`, then calls `generate_content()` with:
- The model name `gemini-3.5-flash-lite` (already defined as `MODEL_NAME`)
- The user's message text as the content
- The system instruction wrapped in `types.GenerateContentConfig(system_instruction=...)`

The function returns a dictionary with:
- `reply`: the text from Gemini's response (empty string if Gemini returns no text)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, and `total_tokens`, read from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: the time in seconds from start to finish, including any retries and waits

**Test:** `test_it_returns_the_answer` checks the reply contains Gemini's text. `test_it_returns_the_real_token_counts` checks the token counts come from the response, not estimates. `test_it_reports_how_long_the_call_took` checks duration is a number >= 0.

### FR2: Retry failed calls up to 3 times

If `generate_content()` raises any exception (network error, rate limit, overload), the function waits and tries again. It makes at most 3 attempts total (the original call plus up to 2 retries). The wait time grows exponentially: 1 second minimum, up to 4 seconds maximum, doubling each time (using tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`).

If all 3 attempts fail, the function raises `GeminiAPIError` with a short message describing the problem.

**Test:** `test_a_failure_is_retried` checks that one failure is followed by a successful retry. `test_it_gives_up_after_three_attempts` checks that after 3 failures the function raises `GeminiAPIError` and stops trying.

### FR3: Return accurate token counts for cost tracking

The token counts must come from Gemini's response metadata, never estimated or invented. These numbers feed into LangSmith's cost calculation through the `@traceable` decorator (which is already in place and must not be changed).

If Gemini returns a response with zero tokens (which shouldn't happen in practice), the function returns those zero values as-is.

**Test:** `test_it_returns_the_real_token_counts` verifies the exact counts from the fake Gemini response appear in the returned dict.

### FR4: Send the system instruction correctly

The system instruction must be passed as part of `types.GenerateContentConfig`, not as plain text in the message. This tells Gemini what role to play (in this case, the FinnacleDesk assistant).

**Test:** `test_it_sends_the_question_and_the_instruction` checks that the config parameter includes `system_instruction` with the given text.

## Guardrails

### GR1: The API key never leaves the environment

The Gemini API key is read from `os.getenv("GEMINI_API_KEY")` and passed directly to `genai.Client()`. The key must never be:
- Printed to console or logs
- Written to any file
- Included in error messages
- Stored in a variable that gets returned

**How enforced:** The function reads the key once from the environment and passes it to the Client constructor. No logging or printing of the key value happens anywhere in the code. At finish, we run a grep check on staged files to confirm no key patterns appear.

**Test:** Manual inspection of the code and the finish checklist's key pattern search.

### GR2: Empty responses are valid, not errors

If Gemini returns a successful response but with empty text, this is not an error. The function returns the empty string as the reply, along with the real token counts. This prevents false alarms when Gemini legitimately has nothing to say (though the user still pays for the input tokens).

**How enforced:** The function checks for `.text` on the response object and returns it as-is, without throwing an error if it's empty.

**Test:** The docstring explicitly says `"" if there is none`, and the handler uses the reply field without checking if it's empty.

### GR3: Duration includes all work, not just success

The duration measurement starts before the first attempt and ends after the final attempt (success or failure). This means retries and exponential backoff waits are included. This gives an honest picture of how long the user waited for an answer.

**How enforced:** The function uses `time.time()` or similar at the start and end of the entire retry block, not just around the successful call.

**Test:** `test_it_reports_how_long_the_call_took` checks a numeric duration is returned. The retry tests implicitly check that retries happen, which would be reflected in a longer duration.

## What This Module Does Not Do

- **No conversation history:** The function takes one message at a time. Multi-turn conversations are for a later module.
- **No image handling:** Only text messages are supported. The handler already rejects images.
- **No prompt engineering:** The system instruction comes from the handler; this function just passes it through.
- **No custom logging:** The existing logger is available but not required by the tests.
- **No changes to other files:** Only `gemini_client.py` changes (the body of `call_gemini()`). The tests, handler, and server stay as they are.
