# Requirements verification questions: Module 4

## Question 1: Vendor normalization for duplicate detection
When comparing vendors to detect duplicates, how should we handle differences beyond capitals and spaces?

A. Only collapse multiple spaces to one and convert to uppercase (recommended)  
B. Also remove punctuation (e.g., "Cafe-Aroma" matches "Cafe Aroma")  
C. Use exact string match after collapsing spaces and converting case  
D. Other (please describe)

**Recommendation:** A — The tests show "CAFE AROMA" matches "Cafe  Aroma ", so we collapse spaces and ignore case. Removing punctuation isn't tested, so we won't add it.

[Answer]:

---

## Question 2: Order of refusal when multiple rules fail
If a claim fails multiple rules (e.g., both duplicate and past deadline), which rule's ID goes in `decided_by`?

A. FIN-008 (duplicate) always wins if it fails (recommended)  
B. The first rule that fails in order (FIN-001, then FIN-003, then FIN-008)  
C. FIN-003 (deadline) takes precedence over FIN-008  
D. Other (please describe)

**Recommendation:** A — The test `test_a_duplicate_wins_over_the_deadline` explicitly checks that a claim that is both duplicate and late is refused with `decided_by == "FIN-008"`.

[Answer]:

---

## Question 3: Date comparison for the deadline
The 30-day rule: does "30 days old" mean the expense_date is exactly 30 days before today, or up to 30 days?

A. Up to and including 30 days passes (recommended)  
B. Less than 30 days passes, exactly 30 fails  
C. The age in calendar days must be <= 30  
D. Other (please describe)

**Recommendation:** A — The test shows expense_date "2026-11-09" with today "2026-12-09" (exactly 30 days) passes, and "2026-11-08" (31 days) fails.

[Answer]:

---

## Question 4: Empty or unknown grade
When the employee's grade is an empty string or not in the meal_limit dictionary, what should happen?

A. Send to manager_review (recommended)  
B. Refuse the claim  
C. Use a default limit  
D. Other (please describe)

**Recommendation:** A — The test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects `decision == "manager_review"` when grade is "". Anything not clearly fine goes to a person, never to automatic approval.

[Answer]:

---

## Question 5: Structure of the checks list
Each check in the returned `checks` list records what was compared. Should the checks appear in a specific order?

A. In rule order: FIN-001, FIN-003, FIN-008 (recommended)  
B. Failed checks first, then passed checks  
C. Order doesn't matter  
D. Other (please describe)

**Recommendation:** A — The test `test_a_claim_that_passes_all_three_rules_is_approved` expects `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`.

[Answer]:

---

## Assumptions

1. **Vendor normalization is simple:** We'll strip leading/trailing spaces, collapse multiple spaces to one, and compare case-insensitively. The tests don't cover punctuation or accents, so we won't handle those.

2. **Date parsing:** The `expense_date` arrives as a string in "YYYY-MM-DD" format. We'll parse it to `datetime.date` for comparison with `today`.

3. **Rule execution always continues:** Even if FIN-001 fails (over the limit), we still check FIN-003 and FIN-008 and record all three checks in the result. The first refusal rule (duplicate or deadline) sets `decided_by`, but manager_review cases leave it empty.

4. **The checks list is always three items:** One for each rule, in order, each with rule_id, name, checked (a string describing what was compared), and passed (boolean).

5. **earlier_claims format:** Each entry has at least `vendor` and `expense_date`. We'll normalize vendor and parse expense_date when building the duplicate set.

