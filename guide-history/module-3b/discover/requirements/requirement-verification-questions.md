# Requirement Verification Questions - Module 3b

## Question 1: Staff ID Pattern Strictness
How strict should the staff ID pattern be when matching in the guard?

**Options:**
- A. The letter E (capitals or lowercase) followed by exactly 3 or 4 digits, as a whole word
- B. The letter E followed by any number of digits
- C. Any pattern that looks like it might be an employee ID
- D. Other (please describe)

**Recommended:** A
**Why:** The student guide explicitly says "The letter E, in capitals or not, followed by three or four digits, as a whole word." This matches our actual employee IDs (E012, E017) without false positives on text like "section E1" or "example123".

[Answer]: A

---

## Question 2: Refusal Message Tone
What should the refusal title and reason say?

**Options:**
- A. Title: "Only your own claims", Reason: "You can only see your own expense claims. Other employees' claims are private."
- B. Generic: "Access denied" with technical details
- C. Explain which employee ID was mentioned
- D. Other (please describe)

**Recommended:** A
**Why:** The student guide specifies exact wording: title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private." This is friendly but firm, and doesn't repeat the other person's ID (which could be information leakage).

[Answer]: A

---

## Question 3: When to Stop at 4 AI Calls
Where in the agent should the 4-call limit be enforced?

**Options:**
- A. The model step counts calls in state; the edge right after it checks the count and decides to stop or continue
- B. The edge after the tool step checks the count
- C. Inside the model step, refuse to call if count >= 4
- D. Other (please describe)

**Recommended:** A
**Why:** The student guide warns: "The model step counts the AI calls in the state. The edge runs right after the model step and only reads that count." If we check after the tool step, the 4th AI call runs its tool, then we throw away the result. Also, LangGraph ignores state changes in edges, so counting there loses the value.

[Answer]: A

---

## Question 4: Agent State Structure
What should the agent's state TypedDict include?

**Options:**
- A. conversation (list of Content), ai_call_count, steps, tool_results, reply, and token counters
- B. Just the conversation and reply
- C. Only what LangGraph requires
- D. Other (please describe)

**Recommended:** A
**Why:** The return dict needs reply, steps, ai_calls, tokens, and tool_results. Everything must be built up step by step in the state so nothing is lost or comes back empty. The conversation list holds the Content objects that Gemini needs to see on each call.

[Answer]: A

---

## Question 5: Tool Failure Handling
What should happen if a tool call fails?

**Options:**
- A. Tell the model about the error; let it decide how to respond
- B. Stop the agent immediately with an error response
- C. Retry the tool call
- D. Other (please describe)

**Recommended:** A
**Why:** The student guide says "Tell the model. The given tool_reply() and tool_step() already handle a failed tool." Tools can fail (network issues, etc.), and the model should know so it can explain to the user or try a different approach.

[Answer]: A

---

## Question 6: Routing Logic in the Edge
When should the edge go back to the model step vs. ending?

**Options:**
- A. After model step: go to tools if model requested tools AND count < 4, else END. After tool step: always go back to model
- B. After model step: go to tools if model requested tools. After tool step: check count and end if >= 4
- C. Use a conditional that checks both the model's request and the count after every step
- D. Other (please describe)

**Recommended:** A
**Why:** The student guide specifies: "The model step counts the AI calls. The edge runs right after the model step and only reads that count: go to the tool step if the model asked for tools and fewer than 4 calls have been made, otherwise end. After the tool step, always go back to the model." This prevents running a tool at call #4 then discarding its result.

[Answer]: A

---

## Assumptions

1. **Staff ID regex pattern:** The pattern `\b[Ee]\d{3,4}\b` matches E followed by 3 or 4 digits as a whole word, with word boundaries preventing matches inside longer strings.

2. **Case-insensitive matching:** Both "E012" and "e012" should be caught. We'll use a case-insensitive regex or convert to uppercase before matching.

3. **Multiple IDs in one message:** If a message contains several staff IDs (e.g., "Compare E012 and E017"), refuse it if ANY of those IDs is not the asker's own.

4. **LangGraph StateGraph structure:** We'll define a TypedDict for state, add nodes for model_step and tool_step, add edges including a conditional routing edge after the model step, and set the entry point.

5. **State changes only in nodes:** Following the rule that "LangGraph ignores any state an edge changes," we'll only modify state inside the step functions, never in routing functions.

6. **Content objects from Gemini:** call_model() returns a "content" field that must be appended to the conversation list unchanged, as Gemini 3 needs to see its own previous replies with their internal signatures.

7. **Tool results format:** call_tool() returns the parsed JSON data. We'll wrap each in {"name": tool_name, "data": result} for the return dict.

8. **Empty reply at limit:** If the agent stops at 4 calls without getting a text reply, we return reply="" and let handler.py convert it to "Please contact the Finance team."

9. **Step ordering:** Steps are appended to a list in state as they happen, so they naturally come back in chronological order.

10. **Model tools format:** list_tools() returns dicts with name, description, and input_schema that call_model() can use directly.

11. **Async functions:** The agent runs inside mcp_runtime's async context, so agent.answer() is async and can await call_model() and call_tool().

12. **No conversation memory:** This module handles only the current message. The conversation list starts with just the user's message and grows only within this single agent.answer() call.
