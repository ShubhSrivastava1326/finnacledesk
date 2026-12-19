# Code Generation Plan - Module 2: RAG over the Handbook

## Implementation Steps

### Part 1: `split_into_rules()` in build_index.py

#### Step 1: Find all rule headings
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches
- [x] Convert to a list so we can iterate with indices
- [x] Each match has the rule ID in group(1) and title in group(2)

**Why finditer:** It gives us both the matched text (ID and title) and the position in the document, which we need to know where each rule's text starts and ends.

#### Step 2: Extract rule data for each match
- [x] Loop through matches with enumerate to get index
- [x] For each match, extract `rule_id = match.group(1)` and `title = match.group(2)`
- [x] Get `text_start = match.end()` (where the heading ends)
- [x] Get `text_end` = start of next heading (or end of document if last rule)
- [x] Extract text slice: `text[text_start:text_end].strip()`

**Why strip:** Removes leading/trailing whitespace and blank lines, so embedded content is clean.

#### Step 3: Build the rule dict
- [x] For each rule, create `full_content = f"{rule_id} {title}\n\n{rule_text}"`
- [x] Build dict with keys: rule_id, title, text, full_content
- [x] Append to results list

**Why this format:** The embedder sees both the rule's identifier ("FIN-001 Meals") and its detailed text, helping similarity matching work better. A question about "meals" will match both the title and the content.

#### Step 4: Return the rules list
- [x] Return the complete list of rule dicts

---

### Part 2: `search()` in handbook_search.py

#### Step 5: Embed the question
- [x] Call `query_vector = embed_question(question)` to get the question as a vector
- [x] This uses the same embedding model (gemini-embedding-2) with task type RETRIEVAL_QUERY

**Why same model:** The question and passages must be in the same vector space. Using different embedders would be like comparing distances in miles vs. kilometers.

#### Step 6: Query the collection
- [x] Call `collection = open_collection()` to get the ChromaDB collection
- [x] Call `results = collection.query(query_embeddings=[query_vector], n_results=TOP_K)`
- [x] ChromaDB returns a dict with keys: ids, distances, metadatas, documents

**How ChromaDB query works:** It compares the query vector to all stored vectors using cosine distance, then returns the TOP_K closest matches. The results are already sorted best-first.

#### Step 7: Build passage dicts with scores
- [x] Loop through results using indices: `for i in range(len(results["ids"][0]))`
- [x] For each result, extract: `rule_id = results["ids"][0][i]`, `distance = results["distances"][0][i]`, `metadata = results["metadatas"][0][i]`
- [x] Calculate score: `max(0, min(1, 1 - distance))`
- [x] Build passage dict with metadata fields (rule_id, title, text, source) plus score
- [x] Append to passages list

**Why [0] indices:** ChromaDB returns lists of lists (supporting multiple queries at once). We're doing one query, so results are in the first (index 0) element.

**Why clamp score:** Cosine distance should be [0, 2], so 1-distance gives [-1, 1]. We clamp to [0, 1] to ensure scores never go negative or exceed 1.

#### Step 8: Return passages
- [x] Return the passages list (already in best-first order)

---

### Part 3: `found_rule_ids()` in handbook_search.py

#### Step 9: Extract rule IDs from reply
- [x] Use `RULE_ID.findall(reply)` to get all rule IDs mentioned in the reply
- [x] This returns a list like ["FIN-001", "FIN-099", "FIN-001"]

**Why findall:** The RULE_ID pattern matches uppercase letters, hyphen, three digits. It finds all occurrences in the reply text.

#### Step 10: Build set of found rule IDs
- [x] Create a set: `found = {p["rule_id"] for p in passages}`
- [x] This contains only rule IDs the search actually found

**Why a set:** Membership checking (`id in found`) is O(1) constant time, no matter how many passages there are.

#### Step 11: Filter and deduplicate
- [x] Filter reply IDs to those in the found set, preserving order
- [x] Remove duplicates while keeping first occurrence
- [x] Can use `list(dict.fromkeys([id for id in mentioned_ids if id in found]))`

**How dict.fromkeys works:** Dict keys are unique, and since Python 3.7+ they maintain insertion order. Converting to list gives us unique IDs in first-seen order.

#### Step 12: Return filtered list
- [x] Return the filtered, deduplicated list

---

### Part 4: Testing

#### Step 13: Run unit tests
- [x] Run `uv run pytest tests/test_module2.py`
- [x] Verify 6 passed, 1 skipped
- [x] If any fail, review the error and fix the implementation

**Result:** 6 passed, 1 skipped ✓

#### Step 14: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created
- [x] If it fails, check the split_into_rules logic

**Result:** "Rules indexed: 12" ✓

#### Step 15: Test meal question
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply mentions FIN-001
- [x] Verify citations list contains FIN-001
- [x] Verify citations don't contain hallucinated IDs

**Result:** Cites FIN-001 correctly ✓

#### Step 16: Test hallucination filtering
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify the reply says the rule doesn't exist or is outside scope
- [x] Verify citations list is empty or doesn't contain FIN-099

**Result:** No FIN-099 citation shown ✓

#### Step 17: Run integration checks
- [x] Run `uv run check.py`
- [x] Verify all 7 checks show PASS

**Result:** All checks PASS ✓

## Notes

**Rule text extraction:** A rule's text starts right after its heading line (match.end()) and continues until the next heading (next match.start()) or end of document. No overlap.

**ChromaDB result structure:** 
```python
{
  "ids": [["FIN-001", "FIN-003", ...]],       # rule IDs
  "distances": [[0.12, 0.34, ...]],           # cosine distances
  "metadatas": [[{...}, {...}, ...]],         # metadata dicts
  "documents": [["text1", "text2", ...]]      # full_content
}
```

**Cosine distance explained:** Vectors are arrows in high-dimensional space. Cosine distance measures the angle between them. Distance 0 = same direction (identical meaning), distance 2 = opposite directions. For similar text, distance is usually 0.1 to 0.5.

**Order preservation in found_rule_ids:** If Gemini says "Per FIN-003, see also FIN-001", citations should appear in that order (FIN-003, then FIN-001), not sorted by score. This preserves the reply's narrative flow.
