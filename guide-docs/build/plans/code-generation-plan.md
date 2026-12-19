# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regex matching
- [x] Define the staff ID pattern: `\b[Ee]\d{3,4}\b` (whole word, 3-4 digits)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Normalize the asker's ID to uppercase for comparison
- [x] Loop through each found ID and check if it matches the asker's ID (case-insensitive)
- [x] If any non-matching ID is found, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- [x] If all IDs match the asker's (or no IDs found), return None

## Step 2: Import required modules in agent.py
- [x] Import `StateGraph` and `END` from `langgraph.graph`
- [x] Import `TypedDict` from `typing`
- [x] Import the helper functions from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

## Step 3: Define AgentState TypedDict in agent.py
- [x] Create `AgentState` class inheriting from `TypedDict`
- [x] Add field `conversation: list` - holds Content objects from Gemini
- [x] Add field `ai_call_count: int` - tracks AI calls made
- [x] Add field `steps: list` - chronological step descriptions
- [x] Add field `tool_results: list` - tool data to return
- [x] Add field `reply: str` - final text reply to user
- [x] Add field `prompt_tokens: int` - total prompt tokens
- [x] Add field `completion_tokens: int` - total completion tokens

## Step 4: Implement model_step() function in agent.py
- [x] Accept `state: AgentState` parameter and return `AgentState`
- [x] Get the MCP session from state (passed through graph invocation)
- [x] Call `list_tools(session)` to get available tools
- [x] Call `call_model(state["conversation"], tools)` to get AI response
- [x] Increment `state["ai_call_count"]` by 1
- [x] Add returned tokens to `state["prompt_tokens"]` and `state["completion_tokens"]`
- [x] Append the AI step description using `ai_step()`
- [x] Append the response content to `state["conversation"]`
- [x] If response has text parts, extract and store in `state["reply"]`
- [x] Return updated state

## Step 5: Implement tool_step() function in agent.py
- [x] Accept `state: AgentState` parameter and return `AgentState`
- [x] Get the last message from `state["conversation"]` (the model's response)
- [x] Extract tool calls from the message's parts
- [x] Get session and asker_id from state
- [x] For each tool call:
  - [x] Call `call_tool(session, tool_name, tool_args, asker_id)`
  - [x] Append result to `state["tool_results"]` as `{"name": tool_name, "data": result}`
  - [x] Append tool step description using `tool_step()`
- [x] Create tool reply message using `tool_reply(tool_calls, results)`
- [x] Append tool reply to `state["conversation"]`
- [x] Return updated state

## Step 6: Implement routing_edge() function in agent.py
- [x] Accept `state: AgentState` parameter and return `str`
- [x] Get the last message from `state["conversation"]`
- [x] Check if the message has tool call parts
- [x] Check if `state["ai_call_count"] < MAX_AI_CALLS`
- [x] If both conditions are true, return `"tools"` (node name for tool_step)
- [x] Otherwise, return `END` (special LangGraph constant)

## Step 7: Build and compile the StateGraph in agent.answer()
- [x] Create `StateGraph(AgentState)` instance
- [x] Add node `"model"` with `model_step` function
- [x] Add node `"tools"` with `tool_step` function
- [x] Add conditional edge from `"model"` using `routing_edge`
- [x] Add regular edge from `"tools"` to `"model"`
- [x] Set entry point to `"model"`
- [x] Compile the graph

## Step 8: Initialize state and invoke the graph in agent.answer()
- [x] Create initial state dict with:
  - [x] `conversation`: list with one Content(role="user", parts=[Part(text=text)])
  - [x] `ai_call_count`: 0
  - [x] `steps`: empty list
  - [x] `tool_results`: empty list
  - [x] `reply`: empty string
  - [x] `prompt_tokens`: 0
  - [x] `completion_tokens`: 0
  - [x] `session`: the MCP session
  - [x] `asker_id`: the asker's ID
- [x] Invoke the compiled graph with the initial state
- [x] Get the final state from the result

## Step 9: Build and return the response dict in agent.answer()
- [x] Extract `reply` from final state
- [x] Extract `steps` from final state
- [x] Extract `ai_calls` count from final state
- [x] Build `tokens` dict with prompt and completion totals
- [x] Extract `tool_results` from final state
- [x] Return dict with all five fields

