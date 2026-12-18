# Requirement Verification Questions - Module 1

## Question 1: Response Text Handling
When Gemini's response has no text (empty or missing), what should `call_gemini()` return in the "reply" field?

**Options:**
- A. Return an empty string `""`
- B. Return a default message like "No response"
- C. Raise an exception
- D. Other (please describe)

**Recommended:** A
**Why:** The docstring says `reply: the answer's text ("" if there is none)`, and `handler.py` expects a string it can display.

[Answer]: A

---

## Question 2: Retry Scope
Which exceptions should trigger a retry attempt?

**Options:**
- A. All exceptions from the Gemini call
- B. Only network/server errors (5xx, timeouts, connection errors)
- C. Only specific Gemini API exceptions
- D. Other (please describe)

**Recommended:** A
**Why:** The tests use a generic `RuntimeError` to simulate failures. Retrying all exceptions is simpler and handles transient issues broadly (network, rate limits, server overload).

[Answer]: A

---

## Question 3: Error Message Content
When all 3 retry attempts fail, what message should `GeminiAPIError` contain?

**Options:**
- A. A generic message like "Gemini API call failed after 3 attempts"
- B. Include the last exception's message
- C. Include retry count and timing details
- D. Other (please describe)

**Recommended:** A
**Why:** `handler.py` already shows a user-friendly message. The error message is for logging, so it should be short and clear about what failed.

[Answer]: A

---

## Question 4: Duration Measurement
Should the duration include the time spent waiting between retry attempts?

**Options:**
- A. Yes, measure total elapsed time including all retries and waits
- B. No, measure only the successful API call time
- C. Return separate timing for each attempt
- D. Other (please describe)

**Recommended:** A
**Why:** From the user's perspective, the total time matters. If Gemini is slow or needs retries, the desk should report the real wait time.

[Answer]: A

---

## Question 5: Token Count Fallback
If the response's `usage_metadata` is missing or incomplete, what should the function do?

**Options:**
- A. Raise an exception (token counts are required)
- B. Return zeros for missing counts
- C. Estimate the counts
- D. Other (please describe)

**Recommended:** A
**Why:** The requirement says "Never estimate or invent them: LangSmith's cost comes from these numbers." Missing token data means something is wrong with the response.

[Answer]: A

---

## Assumptions

1. **API Key validity:** The function assumes `GEMINI_API_KEY` in `.env` is valid. If it's missing or wrong, the Gemini client will raise an exception, which triggers retries and eventually raises `GeminiAPIError`.

2. **LangSmith integration:** The existing `@traceable` decorator will automatically capture the returned dict's `usage_metadata` field. The function just needs to structure the return value correctly.

3. **Response structure:** Gemini's response object will always have a `usage_metadata` attribute with `prompt_token_count`, `candidates_token_count`, and `total_token_count` fields when the call succeeds.

4. **Text extraction:** The response's `.text` property gives the full answer text. If multiple candidates exist, we take the first one (which is what `.text` does by default).

5. **Retry strategy:** Tenacity's `wait_exponential(multiplier=1, min=1, max=4)` means: wait 1 second before retry #1, 2 seconds before retry #2, capped at 4 seconds maximum.
