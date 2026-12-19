# Requirement Verification Questions - Module 3a

## Question 1: Empty Input Model Structure
How should the Pydantic model that validates the tool's (empty) input be structured?

**Options:**
- A. Create an empty class with `pass` only
- B. Create a class that explicitly has no fields defined
- C. Create a class with all fields marked as `Optional` with defaults
- D. Other (please describe)

**Recommended:** B
**Why:** A Pydantic model with no fields defined will accept `{}` as valid input but reject any attempt to pass fields. This explicitly enforces "no inputs allowed."

[Answer]: B

---

## Question 2: Error Message When Asker is Missing
What should the error message say when `ctx.request_context.meta.asker_id` is None?

**Options:**
- A. "Missing asker_id in request metadata"
- B. "Authentication required"
- C. "Cannot determine who is asking"
- D. Other (please describe)

**Recommended:** A
**Why:** The error should be specific for debugging. It tells developers exactly what's missing (asker_id in metadata), not a vague auth error.

[Answer]: B

---

## Question 3: Sorting Order for Claims
The requirement says "newest first". Which field determines the sort order?

**Options:**
- A. `expense_date` (when the expense occurred)
- B. `submitted_on` (when the claim was submitted)
- C. `claim_id` (assuming higher IDs are newer)
- D. Other (please describe)

**Recommended:** B
**Why:** "Newest" for claims typically means most recently submitted, not when the expense occurred. An employee submits older expenses first, then newer ones, so `submitted_on` reflects the claim timeline.

[Answer]: B

---

## Question 4: Date Format in Output
The rule says dates should be "YYYY-MM-DD". Should we convert them, or are they already in this format?

**Options:**
- A. Convert from CSV format to YYYY-MM-DD in the tool
- B. Use dates as-is from the CSV (they're already YYYY-MM-DD)
- C. Parse as date objects, then format
- D. Other (please describe)

**Recommended:** B
**Why:** Looking at the CSV data, dates are already in YYYY-MM-DD format (e.g., "2026-11-28"). We can return them as-is without conversion.

[Answer]: B

---

## Question 5: Handling Unknown Employees
What should the tool return when the asker_id doesn't match any employee in the data?

**Options:**
- A. Raise an error "Unknown employee"
- B. Return an empty list `[]`
- C. Return None
- D. Other (please describe)

**Recommended:** B
**Why:** The test `test_an_unknown_employee_gets_no_claims()` expects `[]`. An unknown employee simply has no claims, which is a valid result, not an error.

[Answer]: B

---

## Question 6: Field Inclusion in Output
Should we include the `decided_by` field in the returned claims, even though it's empty for pending claims?

**Options:**
- A. Include all CSV fields in the output
- B. Omit `decided_by` when it's empty
- C. Include only the fields listed in the test
- D. Other (please describe)

**Recommended:** A
**Why:** The tool's description should document all available fields. The test checks for specific required fields but doesn't prohibit additional ones. Including all fields gives the AI model complete information.

[Answer]: B

---

## Assumptions

1. **CSV file location:** The expense claims are in `data/expense_claims.csv` relative to the project root. The tool will use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to locate it.

2. **CSV format is consistent:** The CSV has headers matching the field names (claim_id, employee_id, expense_date, etc.) and all rows have values for required fields.

3. **No database:** Claims are read from the CSV file each time the tool is called. There's no caching or database connection.

4. **Tool returns JSON string:** Following the `search_handbook` pattern, the tool returns `json.dumps()` of the claims list, not Python objects.

5. **Logging uses logger.info():** Following the existing pattern in `server.py`, we'll log to the existing logger which outputs to stderr by default.

6. **Empty metadata is handled gracefully:** `getattr(ctx.request_context.meta, "asker_id", None)` returns None if meta doesn't exist or has no asker_id attribute.

7. **Case-sensitive employee IDs:** Employee IDs like "E012" must match exactly (case-sensitive) between the metadata and the CSV data.

8. **Amounts stay as strings or numbers:** The CSV has amounts as numbers. We'll return them as-is (likely as numbers in JSON), since the description says "amounts in rupees" without specifying string format.

9. **Status values as-is:** Status can be "approved", "pending", etc. We return whatever is in the CSV without validation or transformation.

10. **The @mcp.tool() decorator pattern:** Following `search_handbook`, we'll use `@mcp.tool()` on a function with a Context parameter, and the function name becomes the tool name.
