# Requirement Verification Questions - Module 1

Please answer these questions to help define the requirements for `call_gemini()`. Each question affects what the function does.

---

## Question 1: Retry behavior on transient errors

When Gemini returns a temporary error (like "503 The model is overloaded"), the function should retry. How many total attempts should it make?

**Options:**
- A. 2 attempts total (1 original + 1 retry)
- B. 3 attempts total (1 original + 2 retries) ✓ **Recommended**
- C. 4 attempts total (1 original + 3 retries)
- D. 5 attempts total (1 original + 4 retries)
- E. Other (please describe)

**Why recommended:** The task rules specify "at most 3 attempts in all," and the test `test_it_gives_up_after_three_attempts` expects exactly 3 calls.

[Answer]:

B

## Question 2: Wait time between retries

When a call fails and we retry, how long should we wait before each attempt?

**Options:**
- A. Fixed 1 second between each retry
- B. Exponential backoff: 1s, then 2s, then 4s ✓ **Recommended**
- C. Exponential backoff: 2s, then 4s, then 8s
- D. No wait, retry immediately
- E. Other (please describe)

**Why recommended:** The task rules specify `wait_exponential(multiplier=1, min=1, max=4)`, which gives 1s minimum, up to 4s maximum, doubling each time.

[Answer]:

B

## Question 3: What to do after all retries fail

If all 3 attempts fail, what should the function do?

**Options:**
- A. Return an empty reply with zero tokens
- B. Return the last error message as the reply
- C. Raise GeminiAPIError with a short message ✓ **Recommended**
- D. Log the error and return None
- E. Other (please describe)

**Why recommended:** The task rules say "raise `GeminiAPIError` with a short message," and the test expects this exception. The handler catches it and shows a friendly message.

[Answer]:

C

## Question 4: Empty response from Gemini

If Gemini responds successfully but returns no text (empty string), what should the function do?

**Options:**
- A. Treat it as an error and retry
- B. Return empty string as the reply, with real token counts ✓ **Recommended**
- C. Raise GeminiAPIError
- D. Return a placeholder message like "(no response)"
- E. Other (please describe)

**Why recommended:** The docstring says return `reply: the answer's text ("" if there is none)`, so an empty reply is valid. The user still gets charged tokens for the call.

[Answer]:

B

## Question 5: Duration measurement

The function must return how long the call took. What should this duration include?

**Options:**
- A. Only the time of the final successful call
- B. Total time including all retries and waits ✓ **Recommended**
- C. Average time across all attempts
- D. Only the actual API call time, excluding waits
- E. Other (please describe)

**Why recommended:** The docstring says "the seconds the call took, including any retries," so the duration should cover everything from start to finish, including failed attempts and wait times.

[Answer]:

B

## Question 6: Token count source

Where should the function read token counts from?

**Options:**
- A. Estimate based on message length
- B. Use fixed values for testing
- C. Read from response.usage_metadata (prompt_token_count, candidates_token_count, total_token_count) ✓ **Recommended**
- D. Query a separate API endpoint
- E. Other (please describe)

**Why recommended:** The task rules say "Read the token counts from the response's `usage_metadata`... Never estimate or invent them: LangSmith's cost comes from these numbers."

[Answer]:

C

## Assumptions

Based on the existing code and tests, I'm making these assumptions:

1. **API key location:** The Gemini API key is in the `.env` file as `GEMINI_API_KEY`, loaded by `load_dotenv()` at the top of `gemini_client.py`.

2. **Model name:** The function uses `MODEL_NAME = "gemini-3.5-flash-lite"` already defined in the file.

3. **Return format:** The function returns a dict with three keys: `reply` (string), `usage_metadata` (dict with `input_tokens`, `output_tokens`, `total_tokens`), and `duration` (float or int, in seconds).

4. **Retry scope:** Only the `generate_content()` call is retried. The Client creation happens once at the start.

5. **What errors to retry:** Any exception from `generate_content()` triggers a retry (the tests use RuntimeError, but real calls might raise other types).

6. **Logging:** The existing logger is available, but the task doesn't require specific log messages.

Please confirm these assumptions are correct, or let me know if any need changing.

---

**Please fill in [Answer]: for each question, then I'll write the requirements document.**
