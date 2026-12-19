# Audit Trail - Module 3b: The Guard and the Agent

## Start, 2026-12-19T12:42:33Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Created guide-docs structure for Module 3b
**Decision:** Starting Module 3b implementation following G.U.I.D.E. workflow

## Requirements Questions, 2026-12-19T12:49:46Z
**Student said:** "done"
**Done:** Requirement verification questions created with 6 questions about staff ID pattern, refusal wording, 4-call limit enforcement, state structure, tool failure handling, and routing logic. File includes 12 assumptions.
**Decision:** Proceeding with requirements document using recommended options.

## Requirements Document, 2026-12-19T12:53:59Z
**Student said:** (continuing)
**Done:** Writing requirements.md with functional requirements for guard.refusal_for() and agent.answer(), guardrails, and test methods.
**Decision:** Using strict staff ID pattern `\b[Ee]\d{3,4}\b`, exact refusal wording from student guide, 4-call enforcement in edge after model step, full state structure with conversation and tracking fields.

## Requirements Approval, 2026-12-19T14:38:16Z
**Student said:** "go ahead"
**Done:** Requirements approved. All 4 checklist items passed: refuse other IDs before AI call, allow own ID, stop at 4 AI calls, return steps in order.
**Decision:** Moving to execution plan.

## Execution Plan, 2026-12-19T14:39:59Z
**Student said:** "approved"
**Done:** Execution plan approved. Changes only guard.py and agent.py. Guard gets regex matching; agent gets LangGraph StateGraph structure.
**Decision:** Moving to code generation plan.

## Code Generation Plan Approval, 2026-12-19T14:53:18Z
**Student said:** "check what is already done and then go ahead"
**Done:** Reviewed guide-state.md showing Code Generation Plan stage complete. Found approved plan with 9 steps in guide-docs/build/plans/code-generation-plan.md. Both stub files (guard.py, agent.py) ready.
**Decision:** Starting code implementation following the approved plan.

## Code and Test Run, 2026-12-19T15:14:12Z
**Student said:** "all correct"
**Done:** Implemented guard.refusal_for() with regex pattern `\b[Ee]\d{3,4}\b` and agent.answer() with LangGraph StateGraph. Fixed name collision (tool_step helper renamed to make_tool_step). All tests pass: pytest 12/12 passed, ask.py commands cite FIN-001 and EXP-0033 correctly, guard refuses other IDs with no AI/tool calls, check.py 8/8 passed.
**Decision:** Moving to Finish stage.

## Finish, 2026-12-19T15:16:22Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3b: the guard and the agent"."
**Done:** All 19 checklist items PASS. Requirements: guard refuses other IDs before AI (refusal step only), allows own ID (12 tests passed), stops at 4 AI calls (test passed), returns ordered steps (test passed). Execution plan: only guard.py and agent.py changed, given files unchanged, no extra features. Code generation plan: StateGraph with model/tool steps and routing edge, state changes only in nodes, uses call_model/call_tool, langgraph 1.2.16. Tests: pytest "12 passed in 15.21s", meal limit cites FIN-001, last claim mentions EXP-0033, refused request shows no AI/tool calls, check.py "8/8 checks passed". Key check found nothing. Staged: agent.py, guard.py, guide-docs/.
**Decision:** Ready to commit with message "Module 3b: the guard and the agent".
