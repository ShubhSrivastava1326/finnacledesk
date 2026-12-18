# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` (modify)
Fill the body of the `call_gemini(message_text, system_instruction)` function with the implementation. The function signature, imports, constants, `GeminiAPIError` class, and `@traceable` decorator remain unchanged.

**What changes:**
- Replace the `raise NotImplementedError(...)` line with the actual implementation
- Add the retry decorator (`@retry(...)`) from tenacity above the function (but below `@traceable`)
- Implement the logic to:
  - Measure start time
  - Create Gemini client with API key from environment
  - Call `client.models.generate_content()` with the specified parameters
  - Extract reply text (or empty string if none)
  - Extract token counts from `usage_metadata`
  - Calculate duration
  - Return the dict with `reply`, `usage_metadata`, and `duration`
  - Handle missing token counts by raising an exception

## Tests to Run

### Existing Tests (all must pass)
1. `uv run pytest tests/test_module1.py` - 6 tests with fake Gemini (1 live test skipped)
   - `test_it_returns_the_answer` - verifies reply extraction
   - `test_it_returns_the_real_token_counts` - verifies token count mapping
   - `test_it_sends_the_question_and_the_instruction` - verifies API call parameters
   - `test_it_reports_how_long_the_call_took` - verifies duration measurement
   - `test_a_failure_is_retried` - verifies retry logic
   - `test_it_gives_up_after_three_attempts` - verifies retry limit

2. `uv run ask.py "What is FinnacleDesk?" --as E012` - end-to-end CLI test with real API
   - Must print a valid JSON response
   - Must include a non-empty reply
   - Must show token usage with counts > 0

3. `uv run check.py` - all 7 integration checks
   - Environment settings
   - Chat page (GET /)
   - Employees endpoint
   - Chat endpoint (POST /api/chat)
   - Gemini API direct call
   - LangSmith tracing config
   - Handler function

### New Tests (optional)
None required. If I want to add extra tests for edge cases (like missing usage_metadata), I would create `tests/test_module1_extra.py`.

## What Will NOT Be Done

1. **No changes to given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or the locked `tests/test_module1.py` remain exactly as they are.

2. **No conversation history:** Module 1 handles only the current message. The `history` field in messages is ignored (Module 3 will use it).

3. **No image support:** The handler already rejects images. `call_gemini()` only processes text.

4. **No configuration options:** The model name, retry strategy, and timeouts are fixed as specified in the requirements.

5. **No additional error handling:** Beyond retries and `GeminiAPIError`, the function lets exceptions propagate naturally (the handler catches them).

6. **No logging of sensitive data:** We won't add logging that could expose the API key or full request/response contents.

## Implementation Order

1. Add the `@retry` decorator with the specified tenacity parameters
2. Implement time measurement (start timer)
3. Create the Gemini client with the API key
4. Call `generate_content()` with the correct parameters
5. Extract the reply text from the response
6. Extract token counts from `usage_metadata` (with validation)
7. Calculate duration (end time - start time)
8. Return the structured dict
9. Run all tests and fix any issues

## Success Criteria

The execution plan is complete when:
- `uv run pytest tests/test_module1.py` shows 6 passed (1 skipped)
- `uv run ask.py` with a real question returns a reply with token counts > 0
- `uv run check.py` shows all 7 checks PASS
