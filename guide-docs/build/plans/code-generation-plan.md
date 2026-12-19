# Code Generation Plan - Module 3a: The Claims Tool

## Implementation Steps

### Step 1: Create the empty input model
- [x] Add a Pydantic model class `GetMyExpenseClaimsInput(BaseModel)` with no fields
- [x] This enforces that the tool accepts zero arguments

**Why this works:** Pydantic will accept `{}` as valid input but reject any attempt to pass fields. This explicitly prevents the AI from specifying an employee ID.

### Step 2: Define the tool function signature
- [x] Create function `get_my_expense_claims(ctx: Context) -> str`
- [x] Add the `@mcp.tool()` decorator above it
- [x] The function takes only the Context parameter (no other inputs)

**Why Context only:** Following the `search_handbook` pattern, tools that need zero inputs just take `ctx`. The annotation system still works because FastMCP inspects the function signature.

### Step 3: Write the tool's docstring
- [x] Write a comprehensive docstring describing what the tool returns
- [x] List all output fields: claim_id, employee_id, expense_date, vendor, category, amount (rupees), status, decided_by, submitted_on
- [x] Specify date format: YYYY-MM-DD
- [x] State explicitly: "Takes no input"

**Why detailed:** The AI model sees this description when deciding whether to use the tool. Clear field descriptions help it understand the data format and explain results to users.

### Step 4: Read and validate asker_id
- [x] Use `asker = asker_id_from(ctx)` to get the asker (this uses the existing helper)
- [x] Check `if not asker: raise RuntimeError("Missing asker_id in request metadata")`
- [x] Log with `logger.info(f"get_my_expense_claims called by {asker}")`

**Why validate early:** Failing fast with a clear error message helps debugging. The error message matches what tests expect ("asker" in the message).

### Step 5: Read the CSV file
- [x] Import csv and Path at the top if not already imported
- [x] Calculate path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read with `csv.DictReader`
- [x] Store all rows in a list

**Why DictReader:** It automatically maps CSV columns to dict keys, so each row becomes `{"claim_id": "EXP-0029", "employee_id": "E013", ...}`.

### Step 6: Filter to asker's claims
- [x] Filter the list: `claims = [row for row in all_claims if row["employee_id"] == asker]`
- [x] This keeps only claims where the employee_id matches who is asking

**Why list comprehension:** Simple, readable, and efficient for small datasets (the CSV has only 6 claims).

### Step 7: Sort by submission date descending
- [x] Sort with `claims.sort(key=lambda c: c["submitted_on"], reverse=True)`
- [x] This puts newest submissions first

**Why submitted_on:** This is when the claim was submitted, which is the relevant timeline for employees checking their claim status.

### Step 8: Return as JSON
- [x] Return `json.dumps(claims, ensure_ascii=False)`
- [x] The `ensure_ascii=False` preserves Unicode characters if any

**Why json.dumps:** Following the `search_handbook` pattern, MCP tools return JSON strings, not Python objects. The client deserializes them.

### Step 9: Run the tests
- [x] Run `uv run pytest tests/test_module3a.py`
- [x] Verify all 7 tests pass
- [x] If any fail, review the error and fix

**Result:** 7 passed in 14.68s ✓

### Step 10: Manual verification with tools_check.py
- [x] Run `uv run tools_check.py --as E017`
- [x] Verify output shows only EXP-0033
- [x] Run `uv run tools_check.py --as E012`
- [x] Verify output shows EXP-0031 and EXP-0027 in that order

**Result:** E017 shows 1 claim (EXP-0033 only), E012 shows 2 claims (EXP-0031, EXP-0027) newest first ✓

### Step 11: Run integration checks
- [x] Run `uv run check.py`
- [x] Verify all 7 checks show PASS

**Result:** All checks PASS ✓

## Notes

**CSV structure:** The file has headers in the first row. DictReader uses these as keys, so we don't need to hardcode column indices.

**Date sorting:** The dates are strings in YYYY-MM-DD format, which sorts correctly lexicographically (alphabetically). No date parsing needed.

**Empty result:** If no claims match the asker, the filtered list is empty `[]`, which `json.dumps` converts to `"[]"`. This is the expected behavior per FR6.

**Error vs empty:** 
- No asker_id in metadata → RuntimeError (the tool can't proceed)
- Asker_id doesn't match any claims → empty list (valid result)

**The existing helper:** `asker_id_from(ctx)` already uses `getattr(ctx.request_context.meta, "asker_id", None)`, so we can reuse it instead of duplicating that logic.

**Tool registration:** The `@mcp.tool()` decorator automatically registers the function as a tool. The function name becomes the tool name, so `get_my_expense_claims()` becomes the "get_my_expense_claims" tool.
