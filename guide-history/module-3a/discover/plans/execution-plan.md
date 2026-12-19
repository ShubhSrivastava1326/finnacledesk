# Execution Plan - Module 3a: The Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool following the pattern of `search_handbook`.

**What changes:**
- Add an empty Pydantic model class for input validation (no fields)
- Add the tool function decorated with `@mcp.tool()`
- Read asker_id from `ctx.request_context.meta` with `getattr()`
- Raise an error if asker_id is None
- Read and parse `data/expense_claims.csv`
- Filter claims to those where `employee_id == asker_id`
- Sort by `submitted_on` descending (newest first)
- Return as JSON string with `json.dumps()`

**What stays the same:**
- All existing code (imports, logger setup, `asker_id_from()` helper, `search_handbook` tool)
- The MCP server initialization and structure

## Tests to Run

### Existing Tests (all must pass)
1. `uv run pytest tests/test_module3a.py` - 7 tests with real MCP server
   - `test_the_tool_exists` - verifies tool is registered
   - `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
   - `test_claims_come_newest_first` - E012's claims are newest-first
   - `test_each_claim_has_the_described_fields` - all 8 fields present
   - `test_the_tool_takes_no_inputs` - input schema has no properties
   - `test_a_call_with_no_asker_is_refused` - error when no metadata
   - `test_an_unknown_employee_gets_no_claims` - E999 returns empty list

2. `uv run tools_check.py --as E017` - manual check
   - Must list EXP-0033 only
   - Must not show claims from other employees

3. `uv run tools_check.py --as E012` - manual check
   - Must list EXP-0031 and EXP-0027 only
   - Must be in newest-first order

4. `uv run check.py` - all 7 integration checks
   - Must show all PASS

### New Tests (optional)
None required. If I want to add extra tests for edge cases, I would create `tests/test_module3a_extra.py`.

## What Will NOT Be Done

1. **No changes to given files:** `mcp_runtime.py`, `handler.py`, CSV data files, and the locked `tests/test_module3a.py` remain unchanged.

2. **No database or caching:** Claims are read fresh from CSV each time. No optimization or persistence layer.

3. **No data validation:** We assume the CSV is well-formed. No validation of date formats, amounts, or enum values.

4. **No agent integration yet:** Module 3b (later) will build the agent that decides when to call this tool. This module just builds the tool itself.

5. **No chat page testing:** The success criteria use `pytest` and `tools_check.py`, not the web UI, since the agent isn't built yet.

6. **No authentication changes:** We trust that `asker_id` in metadata is correct. The desk's session management handles authentication.

## Implementation Order

1. Create the empty Pydantic input model class
2. Define the tool function with `@mcp.tool()` decorator
3. Write the tool's docstring for the AI model
4. Read asker_id from metadata and validate it's not None
5. Read the CSV file into a list of dicts
6. Filter claims to those matching the asker's employee_id
7. Sort filtered claims by `submitted_on` descending
8. Return as JSON string
9. Run all tests and verify success

## Success Criteria

The execution is complete when:
- `uv run pytest tests/test_module3a.py` shows 7 passed
- `uv run tools_check.py --as E017` lists only EXP-0033
- `uv run tools_check.py --as E012` lists only E012's claims in correct order
- `uv run check.py` shows all 7 checks PASS
