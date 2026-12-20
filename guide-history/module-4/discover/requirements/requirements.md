# Requirements: Module 4 - decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or sent to a manager, using three finance rules applied in pure Python. The function stays testable by taking all inputs as arguments—no AI calls, no file reads, no database queries, no system clock.

## Functional requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits are in the rules dictionary: grade "1" gets ₹1,500, grade "2" gets ₹2,000, grade "3" gets ₹2,500. A claim at exactly the limit passes. One rupee over goes to manager review. If the grade is empty or not in the dictionary, send the claim to manager review (anything not clearly fine goes to a person, never to automatic approval).

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Check the 30-day deadline (FIN-003)
The expense date must be at most 30 calendar days before today. An expense exactly 30 days old passes; 31 days old is refused with `decided_by = "FIN-003"`. Parse the expense_date string to a `datetime.date` and compare it with the `today` argument (also a date), never as text.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Detect duplicates (FIN-008)
Refuse the claim if an earlier claim from the same employee has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma " equals "CAFE AROMA". Build a set of (normalized_vendor, expense_date) pairs once from `earlier_claims`, so each duplicate check is a single lookup. If a duplicate is found, refuse with `decided_by = "FIN-008"`.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Return the decision structure
Return a dictionary with `decision`, `decided_by`, and `checks`:
- `decision`: "approved" (all three rules pass), "refused" (duplicate or past deadline), or "manager_review" (over limit, unknown grade, or any other unclear case).
- `decided_by`: "AUTO-001" if approved, "FIN-008" or "FIN-003" if refused (duplicate wins if both fail), or "" if manager_review.
- `checks`: a list of three dictionaries, one per rule in order (FIN-001, FIN-003, FIN-008), each with `rule_id`, `name`, `checked` (a string describing what was compared), and `passed` (boolean).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`, `test_each_check_says_what_was_compared`

## Guardrails

**G1: Duplicates always win.** If a claim is both a duplicate and past the deadline, refuse it as a duplicate (`decided_by = "FIN-008"`), not for the deadline. This prevents an employee from resubmitting an old duplicate and having it refused for a different reason each time.

**G2: Anything unclear goes to a person.** A claim over the limit, or with an unknown grade, goes to manager_review, never to approved. Automatic approval is only for claims that clearly pass all three rules. This keeps the desk from approving something a person should check.

**G3: No side effects.** `decide_claim()` is a pure function: it reads its arguments and returns a result, with no AI calls, no file reads, no database queries, no clock access. Everything it needs arrives as arguments. This makes it easy to test, easy to reason about, and impossible for external systems to change its behavior mid-execution.

**G4: Date comparison is type-safe.** Compare dates as `datetime.date` objects, never as strings. String comparison would treat "2026-02-05" as older than "2026-11-30" (wrong), and wouldn't handle leap years or month lengths.

## How each requirement will be tested

- **FR1 (meal limit):** Unit tests with claims at the limit, one rupee over, and grades "1", "2", "3", and "". The module's locked tests in `tests/test_module4.py` cover all these cases.
- **FR2 (deadline):** Unit tests with expense dates 30 and 31 days before today. The locked tests use `TODAY = date(2026, 12, 9)` and check claims from "2026-11-09" (passes) and "2026-11-08" (fails).
- **FR3 (duplicates):** Unit tests with an earlier claim with the same vendor and date, the same vendor on a different date, and vendors with different capitals and spaces. The locked tests check that "CAFE AROMA" matches "Cafe  Aroma ".
- **FR4 (structure):** Unit tests inspect the returned dictionary's keys and the checks list. The locked test `test_a_claim_that_passes_all_three_rules_is_approved` checks that the checks are in order and all passed.
- **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)", showing that the whole flow (receipt read, decision, and automatic-approval guardrails) works end-to-end.
- **Full suite:** `uv run pytest` passes all tests from earlier modules, proving we haven't broken anything.
- **Code quality:** `uv run check.py` passes every line, checking for type errors and style issues.
