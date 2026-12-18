# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send user questions to Google's Gemini API and return the answer with accurate token counts. The function must handle transient failures by retrying, measure response time, and ensure LangSmith can track the cost of each call.

## Functional Requirements

### FR1: Call Gemini API
The function calls Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies the function sends the correct model, contents, and system instruction.

### FR2: Return Answer Text
The function extracts the answer text from the response and returns it in the `reply` field. If the response has no text, return an empty string `""`.

**Test:** `test_it_returns_the_answer()` checks that the reply field contains Gemini's answer text.

### FR3: Extract Real Token Counts
The function reads token counts from the response's `usage_metadata` and returns them as:
- `input_tokens`: from `prompt_token_count`
- `output_tokens`: from `candidates_token_count`
- `total_tokens`: from `total_token_count`

Never estimate or invent these numbers. If `usage_metadata` is missing or incomplete, raise an exception.

**Test:** `test_it_returns_the_real_token_counts()` verifies the returned counts match the response's actual `usage_metadata` values.

### FR4: Measure Duration
The function measures the total time the call takes, including any retry attempts and waits, and returns it in seconds as the `duration` field.

**Test:** `test_it_reports_how_long_the_call_took()` checks that duration is a number >= 0.

### FR5: Retry on Failure
If a call fails with any exception, retry it. Allow at most 3 attempts in all, waiting longer between each retry (1 second, then 2 seconds, capped at 4 seconds). Use tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried()` verifies that one failure triggers a second attempt that succeeds.

### FR6: Raise Error After 3 Failures
If all 3 attempts fail, raise `GeminiAPIError` with the message "Gemini API call failed after 3 attempts". The handler will convert this into a friendly user message.

**Test:** `test_it_gives_up_after_three_attempts()` checks that exactly 3 attempts are made before raising `GeminiAPIError`.

## Guardrails

### GR1: API Key Security
The API key is read from the environment variable `GEMINI_API_KEY` only. The function never prints, logs, or writes the key to any file. This prevents accidental key exposure in logs, test output, or version control.

**Enforcement:** The function uses `os.getenv("GEMINI_API_KEY")` once when creating the client. The key is never stored in a variable that gets logged or returned.

**Test:** Manual check at Finish stage: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds no keys in staged files.

### GR2: Accurate Cost Tracking
Token counts must be exact values from Gemini's response, never estimated or invented. LangSmith calculates costs from these numbers, so wrong counts would misreport spending.

**Enforcement:** The function reads counts directly from `response.usage_metadata`. If this field is missing, the function raises an exception instead of guessing.

**Test:** `test_it_returns_the_real_token_counts()` verifies counts come from the response object, with an assertion message that says "never make them up."

### GR3: Preserve Integration Points
The given `@traceable` decorator and library versions in `pyproject.toml` must not change. These ensure LangSmith receives the correct data format and the tests run with compatible library versions.

**Enforcement:** Only the function body changes. The decorator line, imports, and `pyproject.toml` stay as given.

**Test:** Visual inspection during code review. The checklist confirms the `@traceable` line is unchanged.

## How Requirements Will Be Tested

1. **Unit tests** (`tests/test_module1.py`): 7 tests use a fake Gemini client to verify the function's logic without needing an API key. These tests confirm the function sends the right data, extracts token counts correctly, retries failures, and gives up after 3 attempts.

2. **Live test** (skipped by default): `test_live_gemini_answers()` calls the real Gemini API to verify end-to-end integration. This runs only when `RUN_LIVE=1`.

3. **CLI test** (`ask.py`): Running `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question through the full stack (handler → call_gemini → Gemini API) and displays the reply with token usage.

4. **Integration checks** (`check.py`): Runs 7 checks including calling `call_gemini()` with a live API key and verifying that it returns a reply with token counts > 0.

5. **Manual inspection**: The Finish stage checks that no API keys appear in staged files using grep with the key pattern.
