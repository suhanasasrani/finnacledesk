# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Import RetryError from tenacity
- [x] Add `from tenacity import RetryError` to the existing imports section
- [x] This allows us to catch tenacity's retry exhaustion and convert it to GeminiAPIError

### Step 2: Define the internal retry-decorated helper function
- [x] Inside `call_gemini()`, define `_attempt_call()` as a nested function
- [x] Apply `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator
- [x] This function creates the Gemini client and calls generate_content
- [x] It takes no parameters (uses variables from outer scope)
- [x] Returns the raw response from Gemini

### Step 3: Create Gemini client inside _attempt_call()
- [x] Call `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create the client
- [x] Store in a variable (e.g., `client`)

### Step 4: Call generate_content with correct parameters
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

### Step 5: Measure start time
- [x] Before calling `_attempt_call()`, capture `start_time = time.time()`
- [x] This ensures the duration includes all retry attempts and waits

### Step 6: Call the retry-decorated function with error handling
- [x] Wrap the call to `_attempt_call()` in try/except
- [x] Catch `RetryError` and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")` from it
- [x] This converts tenacity's retry exhaustion into our custom error

### Step 7: Extract the response text
- [x] Get the reply text from the response with `response.text`
- [x] Handle the case where text might be None or missing by using `getattr(response, "text", "")` or similar
- [x] Store in `reply` variable

### Step 8: Extract token counts from usage_metadata
- [x] Read `response.usage_metadata.prompt_token_count` as `input_tokens`
- [x] Read `response.usage_metadata.candidates_token_count` as `output_tokens`
- [x] Read `response.usage_metadata.total_token_count` as `total_tokens`
- [x] Build the `usage_metadata` dict with these three values

### Step 9: Calculate duration
- [x] Capture `end_time = time.time()` after the response is received
- [x] Calculate `duration = end_time - start_time`
- [x] This includes all retry attempts and exponential backoff waits

### Step 10: Build and return the result dictionary
- [x] Create result dict with three keys:
  - `"reply": reply`
  - `"usage_metadata": {"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`
  - `"duration": duration`
- [x] Return this dict

## Key Implementation Notes

**Retry decorator placement:** The `@retry` decorator goes on the internal `_attempt_call()` function, NOT on `call_gemini()` itself. This keeps the existing `@traceable` decorator intact and working correctly.

**Duration measurement:** Start time is captured BEFORE calling the retry-decorated function, end time AFTER. This ensures the duration includes all retries and waits, as required.

**Error conversion:** Tenacity raises `RetryError` when exhausted. We catch this and raise `GeminiAPIError` with a short message so the handler can show a friendly error.

**Client creation placement:** The client is created inside `_attempt_call()` so each retry attempt uses a fresh client. This is safer than reusing a potentially broken client connection.

**Token count extraction:** We read three specific fields from `response.usage_metadata` and map them to our dict keys (`input_tokens`, `output_tokens`, `total_tokens`). Never estimate or invent these values.

**Empty response handling:** If Gemini returns empty text, we return it as-is (empty string). This is valid per GR2 in requirements.

## Files Changed

- `gemini_client.py` - Add `RetryError` import and replace the function body (approximately 25-30 lines of code)

## No Changes To

- The existing `@traceable` decorator line and its parameters
- The function signature `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- Any other files in the project
