# Requirements Verification Questions - Module 1

Before writing the requirements document, I need to clarify a few implementation details. Please answer each question by writing your choice after `[Answer]:`.

---

## Question 1: Empty response handling
When Gemini returns a response without text (for example, if the model refuses to answer or the response is blocked), what should `call_gemini()` return?

**A.** Return `{"reply": "", "usage_metadata": {...}, "duration": ...}` with an empty string for reply  
**B.** Raise `GeminiAPIError` to let the handler show a friendly error  
**C.** Return a default message like "No response available"  
**D.** Other (please describe)

**Recommended: A** — The docstring says `"" if there is none`, and `handler.py` can handle an empty reply without breaking.

[Answer]: Return `{"reply": "", "usage_metadata": {...}, "duration": ...}` with an empty string for reply

---

## Question 2: What exceptions should trigger a retry?
When should the retry mechanism kick in?

**A.** Only on network errors (timeouts, connection failures)  
**B.** On any exception from `generate_content()` (network errors, rate limits, server errors)  
**C.** Only on specific HTTP status codes like 429 (rate limit) or 503 (overloaded)  
**D.** Other (please describe)

**Recommended: B** — The tests show `RuntimeError("503 The model is overloaded")` being retried, so we should retry on any exception, not just specific types.

[Answer]: The tests show `RuntimeError("503 The model is overloaded")` being retried, so we should retry on any exception, not just specific types.

---

## Question 3: Duration measurement
Should the `duration` field include the time spent on retries and waits, or only the successful call?

**A.** Total time including all retry attempts and waits  
**B.** Only the time of the final successful call  
**C.** Sum of all actual API call times, excluding waits  
**D.** Other (please describe)

**Recommended: A** — The user cares about total response time, and LangSmith should see the full latency including retries.

[Answer]:The user cares about total response time, and LangSmith should see the full latency including retries.

---

## Question 4: Reading the response text
The Gemini response object has a `text` property. Should we read it directly or check for candidates first?

**A.** Read `response.text` directly (it handles empty cases)  
**B.** Check `response.candidates` and extract text from there  
**C.** Try `response.text` and fall back to checking candidates  
**D.** Other (please describe)

**Recommended: A** — The test expects `response.text` to work directly, and the google-genai library handles the edge cases internally.

[Answer]:The test expects `response.text` to work directly, and the google-genai library handles the edge cases internally.

---

## Assumptions

Based on the given files and tests, I'm making these assumptions unless you tell me otherwise:

1. **The API key is always present**: The `.env` file has `GEMINI_API_KEY` set, so we don't need to check for `None` or raise a custom error. If it's missing, `genai.Client()` will fail and that's acceptable.

2. **Token counts are always present**: When Gemini succeeds, `usage_metadata` will have all three token counts. We don't need to handle missing counts or return zeros.

3. **Retries use tenacity decorator**: I'll apply the `@retry` decorator from tenacity to `call_gemini()` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

4. **GeminiAPIError message**: After 3 failed attempts, I'll raise `GeminiAPIError("Gemini API unavailable after 3 attempts")` or similar short message.

5. **No logging of sensitive data**: The function already has logging set up in the module. I won't add any logging that could expose the API key or message content.

Are these assumptions correct, or should I adjust any of them?
