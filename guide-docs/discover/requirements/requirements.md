# Requirements - Module 3a: The Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's expense claims. The critical requirement is access control: an employee must only see their own claims, never another employee's data, regardless of how the AI model phrases the question. This is enforced by reading who is asking from system metadata, not from AI-generated arguments.

## Functional Requirements

### FR1: Return Only the Asker's Claims
The tool returns only expense claims where `employee_id` matches the asker's ID from `ctx.request_context.meta.asker_id`. It reads all claims from `data/expense_claims.csv`, filters to the asker's claims, and returns them as a JSON list.

**Why this matters:** An employee asking "Show me all expense claims" or "What are E017's claims?" should only see their own claims. The access control happens in code, not by trusting the AI to restrict itself.

**Test:** `test_an_employee_sees_only_their_own_claims()` verifies E017 sees only EXP-0033 (their claim), not claims from E012 or others.

### FR2: Sort Claims Newest First
Claims are sorted by `submitted_on` date in descending order (most recent submission first). This shows employees their latest claims at the top of the list.

**Test:** `test_claims_come_newest_first()` verifies E012's claims appear as [EXP-0031, EXP-0027], which is newest to oldest by submission date.

### FR3: Return Complete Claim Data
Each claim in the returned list includes all CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are in YYYY-MM-DD format, amounts in rupees.

**Test:** `test_each_claim_has_the_described_fields()` checks that all 8 required fields are present and dates match the YYYY-MM-DD format.

### FR4: Tool Has Zero Inputs
The tool accepts no parameters at all. A Pydantic model with no fields enforces this, so the AI model has no way to specify an employee ID or any other argument.

**Why this matters:** If the tool had an `employee_id` parameter, the AI might fill it based on the question wording. With zero inputs, there's no way for the model to request someone else's data.

**Test:** `test_the_tool_takes_no_inputs()` verifies the tool's input schema has no properties.

### FR5: Read Asker from System Metadata
The tool reads who is asking with `getattr(ctx.request_context.meta, "asker_id", None)`. The metadata comes from the desk (via `mcp_runtime.py`), never from the AI model. If `asker_id` is None, the tool raises an error.

**Test:** `test_a_call_with_no_asker_is_refused()` verifies that calling the tool without metadata fails with an error mentioning "asker".

### FR6: Handle Unknown Employees Gracefully
If the asker_id doesn't match any employee in the claims data, return an empty list `[]`. This is a valid result (the employee has no claims), not an error.

**Test:** `test_an_unknown_employee_gets_no_claims()` verifies E999 (non-existent) returns an empty list.

## Guardrails

### GR1: Access Control Enforced in Code
Who is asking must come from `ctx.request_context.meta.asker_id`, which the desk sets based on session authentication. The tool never reads employee ID from its arguments, so the AI model has no way to request another employee's data.

**Enforcement:** The tool has zero input parameters (enforced by an empty Pydantic model) and reads asker_id only from metadata using `getattr()`. If metadata is missing, the tool raises an error immediately.

**Test:** `test_the_tool_takes_no_inputs()` verifies zero parameters. `test_a_call_with_no_asker_is_refused()` verifies metadata is required. `test_an_employee_sees_only_their_own_claims()` verifies filtering works.

### GR2: No Output to Standard Output
The MCP server communicates over standard output using JSON-RPC. Any print() statement would corrupt the protocol and break the connection. All logging must go to standard error.

**Enforcement:** The tool uses `logger.info()` which outputs to stderr by default. We never use `print()`.

**Test:** Integration tests in `test_module3a.py` call the real MCP server. If anything prints to stdout, the connection fails and tests error out.

### GR3: Library Version Stability
The module must use `mcp==1.30.0` as pinned in `pyproject.toml`. Changing versions could break compatibility with the client or change API behavior.

**Enforcement:** The pinned version in `pyproject.toml` is not changed.

**Test:** Visual inspection of `pyproject.toml` and successful test runs with the pinned version.

### GR4: Accurate Tool Description for AI
The tool's docstring describes what it returns, each field and its format, and that it takes no input. This description is what the AI model sees when deciding whether to use the tool.

**Enforcement:** The docstring explicitly states "Takes no input" and lists all output fields with their formats (dates as YYYY-MM-DD, amounts in rupees).

**Test:** Manual review of the docstring and successful agent behavior in later modules when the tool is actually called by the AI.

## How Requirements Will Be Tested

1. **Unit tests** (`tests/test_module3a.py`): 7 tests use the real MCP server with test employee IDs to verify filtering, sorting, field presence, zero inputs, and error handling.

2. **Manual tool checks** (`tools_check.py`):
   - `--as E017` should list only EXP-0033
   - `--as E012` should list only E012's claims (EXP-0031 and EXP-0027)

3. **Integration checks** (`check.py`): Runs all 7 checks including MCP server health.

## How MCP Tools Work

**What is MCP (Model Context Protocol)?**
MCP is a standard way for AI applications to offer tools (functions) that the AI model can call. The model sees tool descriptions and decides when to use them, but the actual execution happens in your code, not in the AI.

**The tool lifecycle:**
1. The desk starts the MCP server as a separate process
2. The model sees the tool's name, description, and input schema
3. When appropriate, the model generates a tool call with arguments (JSON)
4. The desk sends the call to the MCP server via `mcp_runtime.py`, adding `asker_id` to metadata
5. The tool function runs, reads the asker from metadata, and returns JSON
6. The desk sends the result back to the model, which incorporates it into the reply

**Why zero inputs matters:**
The model only controls step 3 (what arguments to send). By giving the tool zero inputs, we remove the model's ability to influence whose data is accessed. The access control is in step 5, in our code, where we read the authenticated asker_id from system metadata.

**The security boundary:**
- **Trusted:** `ctx.request_context.meta.asker_id` (set by the desk from session auth)
- **Untrusted:** Tool arguments (generated by the AI model based on user input)
- **Defense:** Read access control data from trusted metadata only, never from arguments
