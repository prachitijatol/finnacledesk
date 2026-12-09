# Code Generation Plan - Module 1: The Gemini Call

## Implementation steps

### Step 1: Set up timing and retry wrapper
- [x] Record the start time with `start_time = time.time()` at the beginning of `call_gemini()`
- [x] Define an inner function `_make_call()` that will do the actual API work
- [x] Decorate `_make_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` to handle retries
- [x] This keeps the duration measurement outside the retry decorator, so it includes wait times

**Why an inner function:** The retry decorator needs to wrap just the API call, but we want to measure the total time including waits. By putting the API call in an inner function and measuring time in the outer function, we get the full duration.

### Step 2: Create the Gemini client and config
- [x] Inside `_make_call()`, create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object

**Why create the client inside:** Each retry should get a fresh client in case connection state matters. The key comes from the environment and never appears in logs.

### Step 3: Extract the response data
- [x] Call the inner function: `response = _make_call()`
- [x] Get the reply text: `reply = response.text if response.text else ""`
- [x] Get token counts: `usage = response.usage_metadata`
- [x] Build the usage dict: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`

**Why check for empty text:** The docstring says reply can be `""`, and Gemini might return empty text if content filters block the response.

### Step 4: Calculate duration and return
- [x] Record end time: `end_time = time.time()`
- [x] Calculate duration: `duration = end_time - start_time`
- [x] Return the dict: `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

**Why measure at the outer level:** This captures the full wall time including all retries and waits between them, which is what the employee experiences.

### Step 5: Handle retry exhaustion
- [x] Wrap the `_make_call()` invocation in a try-except block
- [x] Catch `tenacity.RetryError` (raised when all 3 attempts fail)
- [x] Raise `GeminiAPIError("Gemini unavailable after 3 attempts")` with a short, user-facing message
- [x] The duration is still calculated correctly because the timer started before the try block

**Why catch RetryError:** Tenacity raises this specific exception when retries are exhausted. We convert it to `GeminiAPIError` so the handler can show a friendly message.

### Step 6: Verify the @traceable decorator is unchanged
- [x] Confirm the existing `@traceable` line stays exactly as given
- [x] The decorator is on the outer `call_gemini()` function, not on `_make_call()`
- [x] It will see the returned dict with `usage_metadata` and send it to LangSmith

**Why not touch the decorator:** It's already configured with the right provider and model name. LangSmith reads token counts from our return value automatically.

## Code structure

```
def call_gemini(message_text: str, system_instruction: str) -> dict:
    start_time = time.time()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _make_call():
        # Create client and call Gemini
        ...
        return response
    
    try:
        response = _make_call()
        # Extract reply and tokens
        ...
    except tenacity.RetryError:
        # Raise GeminiAPIError
        ...
    
    duration = time.time() - start_time
    return {"reply": ..., "usage_metadata": ..., "duration": duration}
```

## Testing after each step

After completing all steps:
1. Run `uv run pytest tests/test_module1.py -v` to see each test result
2. If any test fails, read its assertion message and fix before continuing
3. The tests will confirm: answer returned, tokens are real numbers, retries work, duration is measured

