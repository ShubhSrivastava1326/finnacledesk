# Execution Plan - Module 2: RAG over the Handbook

## Files to Change

### 1. `build_index.py` (modify)
Fill the body of `split_into_rules(text)` to parse the cleaned handbook markdown into individual rules.

**What changes:**
- Replace the `raise NotImplementedError(...)` line with the parsing logic
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings
- Extract rule_id and title from each match
- Extract text between consecutive headings
- Build and return the list of rule dicts

**What stays the same:**
- All imports, constants, and helper functions
- The download, cleaning, embedding, and ChromaDB storage logic
- The `main()` function

### 2. `handbook_search.py` (modify)
Fill the bodies of `search(question)` and `found_rule_ids(reply, passages)`.

**What changes in `search()`:**
- Replace the `raise NotImplementedError(...)` line
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with the vector
- Extract passages from results with metadata and calculate scores
- Return TOP_K passages, best first

**What changes in `found_rule_ids()`:**
- Replace the `raise NotImplementedError(...)` line
- Use `RULE_ID.findall()` to extract rule IDs from the reply
- Build a set of rule_ids from passages
- Filter reply IDs to only those in the set, preserving order and removing duplicates
- Return the filtered list

**What stays the same:**
- All imports, constants, `open_collection()`, and `embed_question()`

## Tests to Run

### Existing Tests (all must pass)
1. `uv run pytest tests/test_module2.py` - 6 tests with fake data (1 live test skipped)
   - `test_the_handbook_splits_into_its_12_rules` - verifies 12 rules with valid IDs
   - `test_each_rule_has_its_id_title_and_text` - verifies FIN-001 has correct boundaries
   - `test_the_closest_rule_comes_first` - verifies fake embedder finds FIN-003 first
   - `test_passages_are_best_first_with_all_their_fields` - verifies ordering and fields
   - `test_only_rule_ids_the_search_found_are_kept` - verifies FIN-099 is filtered out
   - `test_a_made_up_rule_is_never_shown_as_a_source` - verifies handler filters citations

2. `uv run build_index.py` - builds the real index
   - Must end with "Rules indexed: 12"
   - Creates `chroma_data/` directory with the vector index

3. `uv run ask.py "What is my meal limit?" --as E012` - real question with citation check
   - Must cite FIN-001 in the reply
   - Citations list must only contain rules the reply names (not hallucinated IDs)

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - hallucination test
   - Must show no citation for FIN-099 (non-existent rule)

5. `uv run check.py` - all 7 integration checks
   - Must show all PASS

### New Tests (optional)
None required. If I want to add extra tests for edge cases, I would create `tests/test_module2_extra.py`.

## What Will NOT Be Done

1. **No changes to given code:** The download, cleaning, embedding in `build_index.py`, the `open_collection()` and `embed_question()` in `handbook_search.py`, and all of `handler.py`, `main.py`, `ui/` remain unchanged.

2. **No changes to locked tests:** `tests/test_module2.py` stays exactly as given.

3. **No version changes:** `chromadb==1.5.9` stays pinned in `pyproject.toml`.

4. **No conversation history yet:** Module 2 still ignores history (that's Module 3).

5. **No custom scoring:** We use ChromaDB's cosine distance directly, converted to score = 1 - distance.

6. **No re-ranking:** Results come back in ChromaDB's order (best first) and we keep that order.

## Implementation Order

### For `split_into_rules()`:
1. Use `RULE_ID_PATTERN.finditer(text)` to find all heading matches
2. For each match, extract rule_id (group 1) and title (group 2)
3. Store the match's end position as the start of this rule's text
4. For each rule, extract text from its start to the next rule's start (or end of text)
5. Trim whitespace from the text
6. Build full_content as `f"{rule_id} {title}\n\n{text}"`
7. Return list of dicts with rule_id, title, text, full_content

### For `search()`:
1. Get query vector with `embed_question(question)`
2. Get collection with `open_collection()`
3. Query collection with `query_embeddings=[query_vector]` and `n_results=TOP_K`
4. Extract results: ids, distances, metadatas from the query result
5. For each result, build a passage dict with metadata fields plus calculated score
6. Score = `max(0, min(1, 1 - distance))`
7. Return the list (already in best-first order from ChromaDB)

### For `found_rule_ids()`:
1. Use `RULE_ID.findall(reply)` to get all rule IDs mentioned in the reply
2. Build a set: `{p["rule_id"] for p in passages}`
3. Filter reply IDs: keep only those in the set, preserving order
4. Remove duplicates while preserving order (can use dict.fromkeys() trick)
5. Return the filtered list

## Success Criteria

The execution is complete when:
- `uv run pytest tests/test_module2.py` shows 6 passed (1 skipped)
- `uv run build_index.py` outputs "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no FIN-099 citation
- `uv run check.py` shows all 7 checks PASS
