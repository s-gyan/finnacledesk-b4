# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send each employee question to Google's Gemini API and return the answer with accurate token counts. The function must handle temporary failures by retrying, ensuring the desk remains reliable even when Gemini is busy.

## Functional Requirements

### FR1: Call Gemini API
**What**: The function creates a Gemini client using the API key from `.env`, then calls `generate_content()` with the employee's message, the system instruction, and the model name.

**How**: Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.

**Test**: `test_it_sends_the_question_and_the_instruction()` verifies the model name, message text, and system instruction are sent correctly.

### FR2: Return accurate token counts
**What**: The function extracts the actual token counts that Gemini reports in the response's `usage_metadata` and returns them. These numbers determine what LangSmith records as the cost of each call.

**How**: Read `prompt_token_count`, `candidates_token_count`, and `total_token_count` from `response.usage_metadata` and return them as `input_tokens`, `output_tokens`, and `total_tokens`.

**Test**: `test_it_returns_the_real_token_counts()` checks that the returned counts match the response's metadata exactly.

### FR3: Return the response text
**What**: The function returns Gemini's answer as the `reply` field. If Gemini sends no text (for example, a blocked or refused response), the function returns an empty string rather than failing.

**How**: Read `response.text` and return it as `reply`. If `response.text` is empty or missing, return `""`.

**Test**: `test_it_returns_the_answer()` checks that the reply contains Gemini's text.

### FR4: Measure total duration
**What**: The function measures how long the entire operation takes, including all retry attempts and waits between them. This shows the user the real latency they experienced.

**How**: Record the start time before the first attempt and the end time after success or final failure, then return the difference in seconds as `duration`.

**Test**: `test_it_reports_how_long_the_call_took()` checks that `duration` is a number greater than or equal to zero.

### FR5: Retry on failure
**What**: When a call to Gemini fails (network error, rate limit, server overload, or any other exception), the function tries again up to 3 times in total, waiting a bit longer between each attempt. This handles temporary issues without burdening the employee with errors.

**How**: Apply tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. This creates exponential backoff: roughly 1 second, then 2 seconds, then 4 seconds.

**Test**: `test_a_failure_is_retried()` verifies that one failure is followed by a successful retry. The test expects exactly 2 calls: the failed attempt and the successful one.

### FR6: Raise error after exhausting retries
**What**: If all 3 attempts fail, the function raises `GeminiAPIError` with a short message. The handler in `handler.py` will catch this and show the employee a friendly reply.

**How**: After tenacity exhausts its retries, wrap the final exception in `raise GeminiAPIError("Gemini API unavailable after 3 attempts")`.

**Test**: `test_it_gives_up_after_three_attempts()` checks that exactly 3 attempts are made before `GeminiAPIError` is raised.

## Guardrails

### GR1: Never expose the API key
**What must never happen**: The API key must never appear in logs, response dictionaries, error messages, or any file other than `.env`.

**How code enforces it**: The function reads the key with `os.getenv("GEMINI_API_KEY")` and passes it directly to `genai.Client()`. It never stores the key in a variable that could be logged or returned. The existing logging in `gemini_client.py` does not log function arguments.

**Test**: Manual review confirms the key is only read from `.env` and never printed. At Finish stage, the key check (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`) must find nothing in staged files.

### GR2: Preserve LangSmith tracing
**What must never happen**: The `@traceable` decorator above `call_gemini()` must remain unchanged so LangSmith can record each call with its token counts and cost.

**How code enforces it**: The function signature and return format match what `@traceable` expects. The given `@traceable` line is not modified.

**Test**: `uv run check.py` includes a live Gemini call that LangSmith traces. The trace shows tokens and cost based on the returned `usage_metadata`.

## Summary
This implementation makes `call_gemini()` reliable and transparent. It calls Gemini correctly, retries on failure, returns accurate token counts for cost tracking, and handles edge cases like empty responses. The desk can now answer employee questions and show them exactly how much each answer cost.
