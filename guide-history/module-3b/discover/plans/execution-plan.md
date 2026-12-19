# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**Current state:** Contains empty `refusal_for(text, asker_id)` function that returns None.

**Changes:**
- Add regex import (`import re`)
- Implement staff ID pattern matching using `\b[Ee]\d{3,4}\b`
- Extract all staff IDs from the message text
- Compare each found ID against the asker's ID (case-insensitive)
- If any non-matching ID is found, return a dict with `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- Otherwise return None

**Why:** This enforces guardrail GR1 (refuse other employees' IDs before any AI call).

### 2. `agent.py`
**Current state:** Contains empty `answer(session, text, asker_id)` async function with MAX_AI_CALLS constant set to 4.

**Changes:**
- Import LangGraph components: `StateGraph`, `END` from `langgraph.graph`
- Import `TypedDict` from `typing`
- Define `AgentState(TypedDict)` with fields: `conversation` (list), `ai_call_count` (int), `steps` (list), `tool_results` (list), `reply` (str), `prompt_tokens` (int), `completion_tokens` (int)
- Implement `model_step(state: AgentState) -> AgentState`: calls `list_tools()`, `call_model()`, increments `ai_call_count`, appends to `conversation` and `steps`, extracts reply if present
- Implement `tool_step(state: AgentState) -> AgentState`: iterates over tool calls from last message, calls `call_tool()`, appends results to `tool_results`, appends `tool_reply()` to `conversation`, appends to `steps`
- Implement `routing_edge(state: AgentState) -> str`: checks if last message has tool calls AND `ai_call_count < MAX_AI_CALLS`; returns "tools" or END
- Build the StateGraph: add nodes for model_step and tool_step, add conditional edge from model_step, add edge from tool_step back to model_step, set entry point to model_step
- Compile and invoke the graph
- Return dict with `reply`, `steps`, `ai_calls`, `tokens`, `tool_results`

**Why:** This implements the agentic loop with guardrail GR2 (stop after 4 AI calls).

## Files Not Changed

- `mcp_runtime.py`: Given runtime, used as-is
- `model_tools.py`: Given helper functions, used as-is
- `handler.py`: Already calls guard then agent, no changes needed
- `tests/test_module3b.py`: Locked test file, must not change
- `pyproject.toml`: Dependencies already pinned to langgraph 1.2.16

## Tests to Write

No new test files. The locked `tests/test_module3b.py` already contains:
- `test_guard_allows_own_id`: verifies guard returns None for own ID
- `test_guard_refuses_other_id`: verifies guard returns refusal for other ID
- `test_agent_calls_tools`: verifies agent calls handbook search and returns structured response
- `test_agent_calls_claims_tool`: verifies agent calls claims tool and mentions EXP-0033
- `test_chat_route_two_messages`: verifies two sequential messages through chat route

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module3b.py` - all tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls in steps
5. `uv run check.py` - all checks must pass

## What We Will Not Do

- Conversation memory across messages (the full build has this)
- Questions back to the user for clarification (the full build has this)
- YAML allow-list for safe queries (the full build has this)
- Custom retry logic or error handling beyond what's in model_tools.py
- Additional test files (the locked tests are sufficient)
- Changes to the MCP server or tools

## Delivery Order

1. Implement `guard.refusal_for()` in `guard.py`
2. Implement `agent.answer()` in `agent.py`
3. Run all 5 test commands
4. Present results with real output

