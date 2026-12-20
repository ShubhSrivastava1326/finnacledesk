# Code generation plan: Module 4

## Steps

- [x] **Step 1:** Add helper function `_normalize_vendor(vendor: str) -> str` that strips leading/trailing spaces, collapses multiple spaces to one, and converts to uppercase. This keeps the duplicate detection logic clear.

- [x] **Step 2:** Build the duplicate set at the start of `decide_claim()`. Loop through `earlier_claims`, normalize each vendor, and add `(normalized_vendor, expense_date)` to a set. This makes each duplicate check O(1).

- [x] **Step 3:** Check FIN-001 (meal limit). Get the limit from `rules["meal_limit"].get(claim["grade"])`. If the grade has no limit or the amount is over the limit, mark as failed. Record the check with what was compared: the amount, the limit (or "no limit"), and the grade.

- [x] **Step 4:** Check FIN-003 (deadline). Parse `claim["expense_date"]` to `datetime.date` using `date.fromisoformat()`. Calculate age as `(today - expense_date).days`. If age > `rules["max_age_days"]`, mark as failed. Record the check with the age and the limit.

- [x] **Step 5:** Check FIN-008 (duplicate). Normalize the claim's vendor and check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set. If found, mark as failed. Record the check with the vendor and date.

- [x] **Step 6:** Determine the decision. If FIN-008 failed, return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`. Else if FIN-003 failed, return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`. Else if FIN-001 failed, return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`. Else all passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`.

- [x] **Step 7:** Run `uv run pytest tests/test_module4.py` and verify all 12 tests pass.

- [x] **Step 8:** Run `uv run pytest` and verify all tests including earlier modules pass.

- [x] **Step 9:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`. Verify the output includes "Approved automatically (AUTO-001)".

- [x] **Step 10:** Run `uv run check.py` and verify every line passes (no type errors, no style issues).
