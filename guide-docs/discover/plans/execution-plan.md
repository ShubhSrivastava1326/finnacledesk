# Execution plan: Module 4

## Files to change

1. **`claim_rules.py`** — Fill in the `decide_claim()` function with:
   - Helper function to normalize vendor names (strip spaces, collapse multiples, uppercase)
   - Build a set of (normalized_vendor, expense_date) pairs from earlier_claims
   - Check FIN-001: meal limit by grade
   - Check FIN-003: 30-day deadline (parse expense_date string to date, compare with today)
   - Check FIN-008: duplicate detection using the set
   - Return the decision structure with decision, decided_by, and checks list

## Tests to run

1. **`uv run pytest tests/test_module4.py`** — The locked tests for this module (12 tests covering all three rules, edge cases, and the decision structure)
2. **`uv run pytest`** — All tests including earlier modules (ensures we haven't broken anything)
3. **`uv run ask.py --receipt receipts/RC-14.png --as E012`** then **`uv run ask.py "Yes, file it" --as E012`** — Integration test through the chat page route, expecting "Approved automatically (AUTO-001)"
4. **`uv run check.py`** — Type checking and code quality (mypy, ruff)

## What we will NOT do

- **No changes to the given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py` are given and work as-is.
- **No changes to the rule card or employees data:** The rules and grades are in `data/rule_card.csv` and `data/employees.csv`. We read them through the given code.
- **No new dependencies:** Everything we need is in the standard library (`datetime` for date handling).
- **No extra features:** Just the three rules as specified. Any suggestions for improvements (logging, additional validation, etc.) go in one line at Finish.

## Unit of work

One function: `decide_claim()` in `claim_rules.py`. This is a single, focused piece of work with clear inputs, outputs, and test coverage.
