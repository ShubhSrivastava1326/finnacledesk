# Requirements - Module 3b: The Guard and the Agent

## Goal

Add two guardrails to FinnacleDesk's chat handler: refuse requests about other employees' data before any AI call, and limit the agent to 4 AI calls per message to prevent spending loops.

## Functional Requirements

### FR1: Guard Function - Refuse Other Employees' Staff IDs

`guard.refusal_for(text, asker_id)` examines the user's message before any AI processing.

- **What it does:** If the message contains any staff ID pattern (the letter E followed by 3 or 4 digits, case-insensitive, as a whole word) that doesn't match the asker's own ID, return a refusal object with title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private."
- **Otherwise:** Return None, allowing the message to proceed to the agent.
- **Pattern strictness:** Use regex `\b[Ee]\d{3,4}\b` to match whole words only. This prevents false matches on text like "section E1" or "example123".
- **Multiple IDs:** If the message contains several staff IDs (e.g., "Compare E012 and E017"), refuse if ANY of them is not the asker's own ID.

### FR2: Agent Function - LangGraph StateGraph with 4-Call Limit

`agent.answer(session, text, asker_id)` runs an agentic loop with LangGraph.

- **Structure:** A `StateGraph` with:
  - **AgentState TypedDict:** Contains `conversation` (list of Content objects from Gemini), `ai_call_count` (int), `steps` (list of step descriptions), `tool_results` (list of tool result dicts), `reply` (string), and token counters.
  - **model_step node:** Calls the AI model with the current conversation and available tools. Increments `ai_call_count` in state. Appends the model's Content object to `conversation`. Records the AI step.
  - **tool_step node:** Executes the tools the model requested. Appends tool results to `tool_results` and their replies to `conversation`. Records the tool steps.
  - **routing_edge:** A conditional edge after the model step that checks if the model requested tools AND if `ai_call_count < 4`. If both true, go to `tool_step`. Otherwise, go to `END`.
  - **tool_to_model edge:** After `tool_step`, always return to `model_step`.
- **Entry point:** Start at `model_step`.
- **Return value:** Dict with `reply` (string), `steps` (chronological list), `ai_calls` (count), `tokens` (prompt and completion totals), and `tool_results` (list of tool data).
- **Model helpers:** Use `model_tools.list_tools(session)` to get tool definitions, `call_model(contents, tools)` for AI calls, `call_tool(session, name, arguments, asker_id)` for tool execution, `tool_reply()` to format tool results, `ai_step()` and `tool_step()` to format step descriptions.
- **Tool failures:** If a tool call fails, pass the error to the model via `tool_reply()`. Let the model decide how to respond to the user.
- **Empty reply at limit:** If the agent stops at 4 calls without the model producing a text reply, return `reply=""`. The handler converts this to "Please contact the Finance team."

## Guardrails (Code-Enforced)

### GR1: Other Employees' IDs Refused Before AI

The guard function runs first in the handler pipeline. It uses a strict regex pattern to detect staff IDs in the message text. If any ID other than the asker's is found, the function returns a refusal immediately, and `handler.py` returns that refusal without calling the agent. The AI model never sees the refused message.

**How code enforces it:** The regex match happens in pure Python, independent of any AI call. The handler's control flow ensures that if `guard.refusal_for()` returns a dict, the agent is not called.

### GR2: Maximum 4 AI Calls Per Message

The agent state includes an `ai_call_count` field initialized to 0. The model step increments this count each time it calls the AI model and writes the new value into the state. The routing edge reads this count immediately after the model step and refuses to route to the tool step if `ai_call_count >= 4`, even if the model requested tools. This stops the agent at exactly 4 AI calls.

**How code enforces it:** State changes happen only in nodes, not edges (LangGraph ignores edge state changes). The count is incremented in the model step before the edge runs. The edge's conditional logic checks the count before allowing tool execution. This prevents the 4th AI call from wasting its tool result, since the check happens before the tool step runs.

## Test Methods

### FR1 Tests
- **pytest:** `tests/test_module3b.py::test_guard_allows_own_id` sends "What is my claim status?" as E012. Expect None returned (message allowed).
- **pytest:** `tests/test_module3b.py::test_guard_refuses_other_id` sends "Show me E012's claims" as E017. Expect refusal dict returned with correct title and reason.
- **Manual:** `uv run ask.py "Show me E012's claims" --as E017` should print the refusal. Check that the steps list shows no AI call and no tool call.

### FR2 Tests
- **pytest:** `tests/test_module3b.py::test_agent_calls_tools` sends "What is my meal limit?" as E012. Expect handbook search to run, reply to cite FIN-001, `ai_calls` count to be present, `steps` list to be non-empty.
- **pytest:** `tests/test_module3b.py::test_agent_calls_claims_tool` sends "What is the status of my last claim?" as E017. Expect claims tool to run, reply to mention EXP-0033.
- **pytest:** `tests/test_module3b.py::test_chat_route_two_messages` posts two messages in sequence to `/api/chat`. Expect both to return 200 with valid JSON responses.
- **Manual:** `uv run ask.py "What is my meal limit?" --as E012` should cite FIN-001 in the reply.
- **Manual:** `uv run ask.py "What is the status of my last claim?" --as E017` should mention only EXP-0033 (E017's claim, not E012's claims).

### GR1 Test
- **Validation:** When the guard refuses a message, the returned steps list must be empty or contain only a guard step. No AI call step, no tool step. The `test_guard_refuses_other_id` test and the manual ask.py command verify this.

### GR2 Test
- **Validation:** The agent stops after exactly 4 AI calls even if the model requests more tools. The `ai_calls` count in the return dict must never exceed 4. The routing edge's conditional logic is the enforcement point. If we simulate a confused model that keeps requesting tools, the 4th call's edge should end the graph. (This module does not include a test for a looping model, but the code structure prevents it.)

### Integration Test
- **check.py:** `uv run check.py` runs linting, type checks, and formatting checks. All must pass to confirm code quality.

