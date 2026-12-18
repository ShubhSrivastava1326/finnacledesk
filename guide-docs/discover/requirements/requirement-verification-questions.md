# Requirement Verification Questions - Module 2

## Question 1: Rule Text Boundaries
When splitting the handbook, how should a rule's text be extracted?

**Options:**
- A. From the end of the heading line to the start of the next heading (or end of document)
- B. Include the heading line in the text
- C. Stop at the next section break (empty line)
- D. Other (please describe)

**Recommended:** A
**Why:** The task says "A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one." This ensures FIN-001's text doesn't include FIN-003's heading.

[Answer]: A

---

## Question 2: Full Content Format
What should the `full_content` field (the text that gets embedded) contain?

**Options:**
- A. Just the rule text without any identifier
- B. Rule ID and title on one line, blank line, then the text: `"FIN-001 Meals\n\n{text}"`
- C. The entire heading line as it appears in markdown, then the text
- D. Other (please describe)

**Recommended:** B
**Why:** The docstring says `full_content = f"{rule_id} {title}\n\n{text}"`. This gives the embedder both the rule's label and its content, helping similarity matching work better.

[Answer]: B

---

## Question 3: Search Score Calculation
How should the similarity score (0 to 1) be calculated from ChromaDB's cosine distance?

**Options:**
- A. score = 1 - distance
- B. score = distance (use it directly)
- C. score = max(0, min(1, 1 - distance)) (clamped to [0,1])
- D. Other (please describe)

**Recommended:** C
**Why:** The task says "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1." Clamping handles any edge cases where distance might be slightly outside [0,1] due to floating-point math.

[Answer]: C

---

## Question 4: Search Result Ordering
In what order should the search return the TOP_K passages?

**Options:**
- A. Best match first (highest score first)
- B. Alphabetical by rule_id
- C. Original handbook order
- D. Other (please describe)

**Recommended:** A
**Why:** The task says "the TOP_K closest passages, best first" and the test verifies "passages are best first". The handler uses `passages[0]["score"]` as the best match score.

[Answer]: A

---

## Question 5: Found Rule IDs - Order
When extracting rule IDs from the reply, what order should they be returned in?

**Options:**
- A. The order they first appear in the reply
- B. The order they appear in the passages (by search score)
- C. Alphabetical order
- D. Other (please describe)

**Recommended:** A
**Why:** The docstring says "in the order the reply first names them." This preserves the reply's narrative flow—if Gemini says "Per FIN-003, see also FIN-001", we show citations in that order.

[Answer]: A

---

## Question 6: Found Rule IDs - Duplicates
If the reply mentions the same rule ID multiple times, should it appear multiple times in the result?

**Options:**
- A. No, return each rule_id only once
- B. Yes, include it every time it appears
- C. Count how many times each appears
- D. Other (please describe)

**Recommended:** A
**Why:** The handler uses the returned IDs to build a citations list—showing FIN-001 twice would be confusing. The phrase "the rule IDs the reply mentions" (plural IDs, not mentions) suggests unique IDs.

[Answer]: A

---

## Assumptions

1. **Handbook structure is consistent:** Every rule follows the pattern `### **RULE-ID Title**` as defined by `RULE_ID_PATTERN`. The saved handbook has 12 rules total.

2. **ChromaDB returns distances:** The `query()` method returns a dict with a `distances` key containing a list of lists (one inner list per query). We'll use `distances[0]` for a single-query search.

3. **Passage metadata fields:** When ChromaDB returns query results, each passage's metadata contains `rule_id`, `title`, `text`, and `source` fields (as set by `build_index()`).

4. **Case-sensitive rule IDs:** Rule IDs like `FIN-001` are case-sensitive. The pattern `\b[A-Z]+-\d{3}\b` matches uppercase letters only.

5. **Rule ID extraction uses the RULE_ID pattern:** The `found_rule_ids()` function uses the same pattern (`RULE_ID`) defined in `handbook_search.py` to find rule IDs in the reply text.

6. **Search never returns more than TOP_K:** ChromaDB's `query(n_results=TOP_K)` limits results, so we don't need additional filtering.

7. **Whitespace trimming:** Rule text should have leading/trailing whitespace trimmed so embedded content is clean.

8. **Empty rules are possible:** If a rule heading appears but has no text before the next heading (edge case), its text would be empty. We'll still include it as a rule with empty text.

9. **Score never exceeds 1.0:** Even though we clamp, well-formed cosine distances from ChromaDB should naturally be in [0, 2] range, so `1 - distance` gives us [−1, 1]. We clamp to [0, 1] for safety.

10. **Reply can mention non-existent rules:** Gemini might hallucinate rule IDs (like FIN-099) that don't exist in the handbook. The filter ensures only real rules (found by search) are cited.
