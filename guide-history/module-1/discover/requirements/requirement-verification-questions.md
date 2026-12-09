# Requirement Verification Questions - Module 1

## Question 1: What should happen when Gemini's response has no text?

The response object from Gemini might have an empty `.text` field (for example, if content filters block it, or the model returns structured data). How should `call_gemini()` handle this?

A. Return an empty string `""` for the reply field  
B. Raise a `GeminiAPIError` and let the desk show the friendly error  
C. Return a default message like "No response available"  
D. Other (please describe)

**Recommended:** A  
**Why:** The docstring says the reply can be `""`, and `handler.py` already shows whatever comes back. This keeps `call_gemini()` simple: it reports what Gemini said, not what the desk should do about it.

[Answer]:A


## Question 2: Should we retry on all exceptions, or only on specific ones?

Gemini might fail for different reasons: the model is busy (503, should retry), the API key is wrong (401, should not retry), or the network is down. What errors should trigger a retry?

A. Retry on any exception  
B. Retry only on HTTP 5xx errors (server busy, timeout)  
C. Retry only on `google.api_core.exceptions.ServiceUnavailable` or similar  
D. Other (please describe)

**Recommended:** A  
**Why:** The tests expect retries on a generic `RuntimeError("503 The model is overloaded")`, and the task is to make the desk reliable, not to debug Gemini's errors. Retrying any failure catches transient issues. After 3 attempts, we give up and show the friendly error.

[Answer]:A, Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.


## Question 3: Should the duration include the time spent waiting between retries?

The function must return how long the call took. If the first attempt fails at 0.5s, we wait 1s, then succeed at 0.5s, is the duration 1.0s (just the API calls) or 2.0s (total wall time)?

A. Total wall time, including waits  
B. Sum of API call times only  
C. Time of the last successful attempt  
D. Other (please describe)

**Recommended:** A  
**Why:** The employee sees how long they waited for an answer, and that's the total wall time. It also matches what `handler.py` shows: the full "seconds" for the AI step.

[Answer]:A


## Question 4: What if the response's usage_metadata is missing or incomplete?

Gemini should always include token counts, but APIs can change. If `usage_metadata` or one of its fields is missing, should we:

A. Let the code crash with an AttributeError (fail fast)  
B. Use zero for any missing count  
C. Raise a `GeminiAPIError`  
D. Other (please describe)

**Recommended:** A  
**Why:** The tests check that we read the real counts, and the docstring says we never make them up. If the counts are missing, something is wrong with the API or the test setup, and crashing tells us immediately. The alternative is silently reporting wrong numbers to LangSmith, which would hide the problem.

[Answer]: B, Don't handle it specially. Read the token counts from usage_metadata, mapped as in the answer about token names.


## Question 5: What exponential backoff parameters should we use?

Tenacity's `wait_exponential` takes a multiplier, min, and max. The rule suggests `multiplier=1, min=1, max=4`. That means:
- Attempt 1 fails → wait 1 second (2^0 = 1, capped by min=1)  
- Attempt 2 fails → wait 2 seconds (2^1 = 2)  
- Attempt 3 fails → give up (no wait after last attempt)

Is this the pattern you want?

A. Yes, use `wait_exponential(multiplier=1, min=1, max=4)`  
B. Wait longer: `multiplier=2, min=2, max=8`  
C. Wait less: `multiplier=0.5, min=0.5, max=2`  
D. Other (please describe)

**Recommended:** A  
**Why:** The rule specifies these exact parameters, and they give a reasonable backoff (1s, 2s) without making the employee wait too long. The desk is for quick answers, so shorter waits are better.

[Answer]:A


## Assumptions

If you don't answer a question, I will use the recommended option and continue. Here are the other assumptions I'm making:

1. **The `@traceable` decorator is already configured correctly.** I won't change it or its parameters; LangSmith will read the `usage_metadata` dict from the return value.

2. **The Gemini client's `.generate_content()` method is synchronous.** I won't use `asyncio` or `await`; the tests and the handler call it directly.

3. **The function does not log the API key.** The logger is already set up in the module, but I won't log the key, the full request, or the full response (which might contain the key in headers). I'll log only high-level events like "Gemini call succeeded" or "Retry attempt N".

4. **The function does not validate the message or instruction.** `handler.py` already checks for empty messages. `call_gemini()` just sends what it gets.

5. **The retry decorator goes on the actual API call, not the whole function.** I'll wrap the `generate_content()` call in a helper or use tenacity's decorator pattern so the duration includes all retries.

