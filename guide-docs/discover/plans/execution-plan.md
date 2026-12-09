# Execution Plan - Module 1: The Gemini Call

## Files to change

### 1. `gemini_client.py`
**Current state:** The function body has only `raise NotImplementedError("Module 1: fill in call_gemini()")`.

**Changes:**
- Replace the NotImplementedError with the implementation
- Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Wrap the API call in a retry decorator: `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- Measure the total duration with `time.time()` before and after the call (including retries)
- Call `client.models.generate_content()` with the model name, message, and system instruction config
- Extract the reply text from `response.text` (or `""` if empty)
- Extract token counts from `response.usage_metadata` and map them to the dict keys: `input_tokens`, `output_tokens`, `total_tokens`
- Return the dict with `reply`, `usage_metadata`, and `duration`
- If all 3 attempts fail, catch the tenacity exception and raise `GeminiAPIError("Gemini unavailable after 3 attempts")`

**Lines affected:** Approximately lines 42-44 (the function body), expanding to about 25-30 lines.

**Why this file:** This is the only file we're implementing. All other files are given and working.

## Tests to write

No new test files. The locked test suite `tests/test_module1.py` already has 7 tests that cover:
- Returning the answer text
- Returning real token counts
- Sending the question and instruction correctly
- Measuring duration
- Retrying once on failure
- Giving up after 3 failures
- Live Gemini call (skipped unless RUN_LIVE=1)

If I need an extra test (for example, to verify empty text handling), I'll add `tests/test_module1_extra.py`.

## What we will not do

1. **No changes to handler.py or the error message format.** The handler already turns `GeminiAPIError` into a friendly reply; we just raise the exception.

2. **No special handling for specific error types.** We retry on any exception, as confirmed in the requirements. The desk's job is reliability, not debugging Gemini's error codes.

3. **No async code.** The Gemini client and all tests use synchronous calls. We'll use tenacity's synchronous `@retry` decorator.

4. **No logging of sensitive data.** We can log "Gemini call succeeded" or "Retry attempt N", but not the API key, request contents, or response (which might leak conversation data).

5. **No validation or preprocessing of inputs.** The handler already checks for empty messages; `call_gemini()` just sends what it receives.

6. **No changes to pyproject.toml.** The dependencies (google-genai, tenacity, langsmith) are already listed and installed.

## Verification steps

After implementing:

1. Run `uv run pytest tests/test_module1.py` → all tests pass (live test skipped)
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` → prints reply with token counts > 0
3. Run `uv run check.py` → all 7 checks pass
4. Student tests in browser → message gets a reply with tokens shown

