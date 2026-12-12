# Execution Plan - Module 1: The Gemini Call

## Scope
This module implements one function: `call_gemini(message_text, system_instruction)` in `gemini_client.py`. Everything else in the project is already complete and working.

## Files to Change

### 1. `gemini_client.py`
**What changes**: Replace the `raise NotImplementedError(...)` line in the body of `call_gemini()` with the implementation.

**What stays the same**: 
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line above the function
- The function signature `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- The docstring

**Implementation steps**:
1. Add the `@retry` decorator from tenacity above the function (but below `@traceable`)
2. Record the start time before making any call
3. Create the Gemini client with the API key from `.env`
4. Call `generate_content()` with the model name, message, and system instruction
5. Extract the response text (or empty string if none)
6. Extract the three token counts from `usage_metadata`
7. Calculate the duration
8. Return a dict with `reply`, `usage_metadata`, and `duration`
9. Wrap retry exhaustion in `GeminiAPIError`

## Tests to Run

### 1. Unit tests: `uv run pytest tests/test_module1.py`
These tests use a fake Gemini client, so no API key is needed. They verify:
- The function sends the correct parameters to Gemini
- Token counts are read from the response, not made up
- The reply text is returned correctly
- Duration is measured
- Failed calls are retried
- After 3 failures, `GeminiAPIError` is raised

The live test (`test_live_gemini_answers`) is skipped unless `RUN_LIVE=1` is set.

### 2. Integration test: `uv run ask.py "What is FinnacleDesk?" --as E012`
This calls the real Gemini API through the full stack: `ask.py` → `handler.py` → `gemini_client.py` → Gemini API. It verifies the function works with a real API key and returns real token counts.

### 3. Full check: `uv run check.py`
This runs all setup verification checks, including a live Gemini call that LangSmith traces. It confirms the entire desk works end-to-end.

## What This Module Will NOT Do

This module only implements `call_gemini()`. It does not:
- Change how `handler.py` calls the function or formats the response
- Modify the chat page UI or server endpoints
- Add conversation history support (that's Module 3)
- Add image support (the handler already rejects images politely)
- Change the model name or add model selection
- Add custom logging beyond what's already in the module
- Modify any test files

## Order of Work

1. **Write the implementation** in `gemini_client.py`
2. **Run unit tests** to verify retry logic and token count handling
3. **Run integration test** (`ask.py`) to verify real Gemini calls work
4. **Run full check** (`check.py`) to verify the entire desk works
5. **Review** the code against requirements before finishing

This is one unit of work: a single function implementation that makes the desk functional.
