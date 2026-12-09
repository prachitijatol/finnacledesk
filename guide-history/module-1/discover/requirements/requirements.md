# Requirements - Module 1: The Gemini Call

## Goal

Implement `call_gemini()` so FinnacleDesk can answer employee questions reliably through Google's Gemini API, tracking the real token usage for cost monitoring in LangSmith.

## Functional Requirements

### FR1: Call Gemini with the question and system instruction
`call_gemini(message_text, system_instruction)` creates a Gemini client with the API key from the environment (`GEMINI_API_KEY`), then calls `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined as "gemini-3.5-flash-lite")
- `contents=message_text` (the employee's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` checks that the fake Gemini receives the model name, the message text, and the instruction in the config.

### FR2: Return the answer text and real token counts
The function returns a dict with three fields:
- `reply`: the text from `response.text`, or `""` if empty
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens`, read from the response's `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, `usage_metadata.total_token_count`
- `duration`: the total seconds the call took (a float), including any retries and waits

The token counts must come from Gemini's response, never estimated or invented. LangSmith uses these numbers to calculate cost.

**Test:** `test_it_returns_the_answer` checks the reply; `test_it_returns_the_real_token_counts` checks the token dict matches what the fake Gemini sent; `test_it_reports_how_long_the_call_took` checks duration is a number >= 0.

### FR3: Retry on failure, then raise GeminiAPIError
If `generate_content()` raises any exception, the function tries again. It makes at most 3 attempts in all, waiting 1 second after the first failure, then 2 seconds after the second. This uses tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

If all 3 attempts fail, the function raises `GeminiAPIError` with a short message like "Gemini unavailable after 3 attempts". The handler catches this and shows the employee a friendly error.

**Test:** `test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds; `test_it_gives_up_after_three_attempts` checks that three failures raise `GeminiAPIError` and make exactly 3 calls.

## Guardrails

### GR1: The API key never leaves the environment
The key is read from `os.getenv("GEMINI_API_KEY")` and passed directly to the Gemini client. It is never printed to the console, logged, or written to any file. The logger can record events like "Gemini call succeeded" or "Retry attempt", but not the key itself or any headers that might contain it.

**Test:** Manual inspection of the code and running the key check at Finish: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### GR2: The @traceable decorator stays unchanged
The `@traceable` line above `call_gemini()` is already configured to send each call to LangSmith with the model name and provider. The function does not change this line or its parameters. LangSmith reads `usage_metadata` from the returned dict to calculate cost.

**Test:** `test_it_returns_the_real_token_counts` verifies the token dict is in the return value; LangSmith tracing is confirmed by `uv run check.py`.

### GR3: Only gemini_client.py changes
The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) are not modified. If we write an extra test, it goes in a new file like `tests/test_module1_extra.py`.

**Test:** Execution plan review and git diff before commit.

## How each requirement will be tested

1. **Unit tests:** `uv run pytest tests/test_module1.py` runs the locked test suite with a fake Gemini client. All tests must pass (the `@pytest.mark.live` test is skipped unless `RUN_LIVE=1`).

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question to Gemini and prints the reply JSON. The output must include a non-empty reply and token counts > 0 in the `usage` field.

3. **Full system check:** `uv run check.py` runs 7 checks including calling the handler and verifying the chat endpoint. Every line must print `PASS`.

4. **Manual chat page test:** After approval, the student will test through the browser at `http://127.0.0.1:8000`, send a message, and confirm the reply appears with token counts underneath.

