# Code Generation Plan - Module 1: The Gemini Call

This plan describes the steps to implement `call_gemini()` in `gemini_client.py`. Each checkbox will be ticked as the step is completed.

## Implementation Steps

### Step 1: Add retry decorator
- [x] Import `retry` from tenacity at the top of the file (already imported, verify)
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator above `call_gemini()`, below the existing `@traceable` decorator
- [x] This makes the entire function retry up to 3 times with exponential backoff

### Step 2: Set up timing measurement
- [x] Record the start time using `time.time()` at the beginning of the function body
- [x] This captures when the first attempt begins, so the duration includes all retries and waits

### Step 3: Create Gemini client
- [x] Create the client with `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] This reads the key from `.env` without storing it in a variable that could be logged

### Step 4: Call generate_content
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] This sends the question to Gemini with the system instruction that defines the desk's personality

### Step 5: Extract response text
- [x] Get the reply text with `reply = response.text if response.text else ""`
- [x] This handles cases where Gemini returns no text (blocked or refused responses)

### Step 6: Extract token counts
- [x] Read `usage = response.usage_metadata`
- [x] Create the usage dict with `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`
- [x] These are the real counts from Gemini, which LangSmith uses for cost calculation

### Step 7: Calculate duration
- [x] Record the end time with `end_time = time.time()`
- [x] Calculate duration with `duration = end_time - start_time`
- [x] This gives total latency including all retry attempts and waits

### Step 8: Return the result
- [x] Return a dict with three keys: `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`
- [x] This format matches what `handler.py` expects and what `@traceable` needs for LangSmith

### Step 9: Handle retry exhaustion
- [x] Wrap the entire implementation in a try-except block that catches tenacity's `RetryError`
- [x] In the except block, raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`
- [x] This converts tenacity's exception into the error that `handler.py` knows how to handle

## Verification After Each Step

After completing all steps:
1. **Read the code** to verify it matches the requirements
2. **Run unit tests** (`uv run pytest tests/test_module1.py`) to verify retry logic
3. **Run integration test** (`uv run ask.py "What is FinnacleDesk?" --as E012`) to verify real API calls
4. **Run full check** (`uv run check.py`) to verify everything works end-to-end

## Code Style Notes

- Use the existing logging setup; don't add new log statements
- Keep variable names simple and clear: `client`, `response`, `reply`, `usage`, `duration`
- Let exceptions from `generate_content()` bubble up so tenacity can retry them
- The code should be about 15-20 lines, keeping it readable for a student learning API integration
