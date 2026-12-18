# Requirements - Module 2: RAG over the Handbook

## Goal
Implement three functions to enable retrieval-augmented generation (RAG): parse the Finance handbook into searchable rules, find the most relevant rules for a question using vector similarity, and filter citations to show only rules the search actually found. This prevents Gemini from citing made-up rules like FIN-099, keeping the finance team's sources trustworthy.

## Functional Requirements

### FR1: Parse Handbook into Rules
`split_into_rules(text)` in `build_index.py` parses the cleaned handbook markdown and returns a list of rule dicts, in handbook order. Each dict contains:
- `rule_id`: The rule identifier (e.g., "FIN-001") extracted by `RULE_ID_PATTERN`
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's content, from the end of its heading to the start of the next heading (or end of document), with whitespace trimmed
- `full_content`: The text to be embedded, formatted as `f"{rule_id} {title}\n\n{text}"`

A rule's text must not include the next rule's heading, so boundaries are precise.

**Test:** `test_the_handbook_splits_into_its_12_rules()` verifies 12 rules are found with valid IDs. `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" but not "FIN-003", proving boundaries are correct.

### FR2: Search for Relevant Passages
`search(question)` in `handbook_search.py` returns the TOP_K (5) most relevant handbook passages for a question, ordered best match first. Each passage dict contains:
- `rule_id`, `title`, `text`, `source`: From the passage's metadata in ChromaDB
- `score`: Similarity score from 0 to 1, calculated as `max(0, min(1, 1 - cosine_distance))`

The function uses `embed_question()` to convert the question to a vector, then queries the ChromaDB collection using `open_collection()`.

**How vector search works:** Each rule was embedded (turned into a vector of numbers) when the index was built. The question is embedded the same way. ChromaDB finds which rule vectors point in the most similar direction (smallest cosine distance = most similar meaning), not just matching keywords.

**Test:** `test_the_closest_rule_comes_first()` with a fake embedder pointing at FIN-003 verifies it comes first. `test_passages_are_best_first_with_all_their_fields()` checks scores are descending and all fields are present.

### FR3: Filter to Found Rule IDs Only
`found_rule_ids(reply, passages)` in `handbook_search.py` extracts rule IDs from Gemini's reply text and returns only those that the search actually found, in the order the reply first mentions them, with no duplicates.

This is **plain Python string processing with regex**, not an AI call. The function:
1. Finds all rule IDs in the reply using the `RULE_ID` pattern (`\b[A-Z]+-\d{3}\b`)
2. Builds a set of rule IDs from the passages for fast lookup
3. Filters the reply's IDs to those in the set, preserving first-mention order and removing duplicates

**Why this matters:** Gemini might mention FIN-099 (which doesn't exist) or FIN-007 (which exists but wasn't in the search results). The desk must only cite rules it actually found, so the finance team can verify the sources.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies FIN-099 is filtered out when passages contain only FIN-001 and FIN-003. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms the handler's citations list excludes FIN-099.

## Guardrails

### GR1: Exact Rule Boundaries
Each rule's text must end exactly before the next rule's heading begins. If FIN-001's text included "### **FIN-003 Submission deadline**", the embedder would learn wrong associations.

**Enforcement:** The splitting logic uses regex to find all heading positions, then extracts text between consecutive headings. The last rule's text extends to the end of the document.

**Test:** `test_each_rule_has_its_id_title_and_text()` verifies FIN-001's text does not contain "FIN-003".

### GR2: Score Accuracy
The similarity score must be `1 - cosine_distance`, clamped to [0, 1]. Scores guide confidence levels: ≥0.7 is "verified", <0.7 is "partial". Wrong scores would mislead users about answer quality.

**Enforcement:** The search function clamps the calculated score: `max(0, min(1, 1 - distance))`.

**Test:** `test_the_closest_rule_comes_first()` checks the best match has score > 0.99. `test_passages_are_best_first_with_all_their_fields()` verifies all scores are in [0, 1].

### GR3: No Hallucinated Citations
A rule ID that the search didn't find must never appear in the citations list, even if Gemini mentions it. This prevents the desk from citing non-existent rules or rules that don't answer the question.

**Enforcement:** `found_rule_ids()` uses a set intersection: only IDs in both the reply AND the passages are returned. The handler builds citations from this filtered list only.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` has Gemini mention both FIN-001 (found) and FIN-099 (not found). Only FIN-001 appears in citations.

### GR4: ChromaDB Version Stability
The module must use `chromadb==1.5.9` as pinned in `pyproject.toml`. Newer versions might change the query API or distance calculations, breaking compatibility.

**Enforcement:** The pinned version in `pyproject.toml` is not changed. UV installs exactly this version.

**Test:** Visual inspection of `pyproject.toml` and successful test runs with the pinned version.

## How Requirements Will Be Tested

1. **Unit tests** (`tests/test_module2.py`): 6 tests use a saved handbook, fake embedder, and throwaway ChromaDB collection to verify splitting, searching, and filtering logic without needing an API key.

2. **Index building** (`build_index.py`): Running the script downloads the handbook, splits it into 12 rules, embeds them with Gemini, and stores them in ChromaDB. The output "Rules indexed: 12" confirms splitting worked.

3. **Real search tests** (`ask.py`):
   - "What is my meal limit?" should cite FIN-001 (the meals rule)
   - "What does rule FIN-099 say?" should show no citation for FIN-099 (it doesn't exist)

4. **Integration checks** (`check.py`): Runs all 7 checks including handler and Gemini API calls.

5. **Live search test** (skipped by default): `test_live_the_meal_question_finds_fin_001()` uses the real index and API to verify "What is my meal limit?" finds FIN-001 in the top 3 results.

## RAG Explained Simply

**What RAG does:** Instead of relying on what Gemini learned during training (which might be outdated or made-up), we give Gemini the actual handbook text as context. It's like open-book vs. closed-book: RAG is the open-book test.

**The three steps:**
1. **Retrieve:** Find the most relevant rules from the handbook using vector similarity
2. **Augment:** Add those rules as context to the prompt we send to Gemini
3. **Generate:** Gemini writes an answer based on the provided context, citing rule IDs

**Why vectors work:** "What is my meal limit?" and "How much can I spend on food?" use different words but have similar meaning. Vector embeddings capture meaning, so both questions find FIN-001 (the meals rule) even though FIN-001 doesn't contain the word "limit" or "spend."

**The hallucination problem:** Without filtering, Gemini might cite FIN-099 because it sounds like a plausible rule ID. Our filter ensures only real rules appear as sources, so the finance team can trust every citation.
