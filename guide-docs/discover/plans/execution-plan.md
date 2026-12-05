# Execution Plan - Module 2: RAG over the handbook

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**Current state:** Function raises `NotImplementedError`  
**Changes needed:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the cleaned text
- For each match, extract `rule_id` (group 1) and `title` (group 2)
- Slice text from after the heading to before the next heading (or end of file)
- Build dict with `rule_id`, `title`, `text` (trimmed), and `full_content`
- Return list of dicts in handbook order

**Why this order:** This must work first because `build_index.py` depends on it to create the vector index, and the tests for the other functions need the index structure.

---

### 2. `handbook_search.py` - Implement `search()`
**Current state:** Function raises `NotImplementedError`  
**Changes needed:**
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to get results
- Extract `ids`, `distances`, `metadatas` from the query result
- For each result, build a dict with metadata fields plus `score = max(0.0, min(1.0, 1 - distance))`
- Return list of passage dicts

**Why this order:** Once rules are split and indexed, search must work to retrieve passages before we can test citation filtering.

---

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**Current state:** Function raises `NotImplementedError`  
**Changes needed:**
- Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Iterate through reply IDs in order, keeping only those in the found set
- Use a seen-set to avoid duplicates while preserving first-mention order
- Return the filtered list

**Why this order:** This depends on search returning passages with `rule_id` fields, so it comes last. It's also the simplest function (pure Python, no API calls).

---

## Tests to Write

**No new test files needed.** The locked `tests/test_module2.py` covers all three functions:
- `test_the_handbook_splits_into_its_12_rules` - validates split count and IDs
- `test_each_rule_has_its_id_title_and_text` - validates rule boundaries
- `test_the_closest_rule_comes_first` - validates search scoring
- `test_passages_are_best_first_with_all_their_fields` - validates search fields and ordering
- `test_only_rule_ids_the_search_found_are_kept` - validates citation filtering
- `test_a_made_up_rule_is_never_shown_as_a_source` - end-to-end citation test
- `test_live_the_meal_question_finds_fin_001` - live test (skipped without RUN_LIVE=1)

---

## What We Will NOT Do

**No changes to:**
- `handler.py` - already calls our functions correctly
- `main.py`, `ui/` - web interface works as-is
- `gemini_client.py` - Module 1 code is complete
- `tests/test_module2.py` - locked, cannot be modified
- Embedding logic in `build_index.py` - given and working
- ChromaDB settings or version (1.5.9) - pinned correctly

**No new features:**
- No caching of search results (not required)
- No adjustable TOP_K or score thresholds (constants are fine)
- No fuzzy matching of rule IDs (exact regex match is sufficient)
- No re-ranking of search results (Chroma's cosine distance is enough)

**Why:** The module scope is narrow: three functions that parse, search, and filter. The existing infrastructure handles everything else.

---

## Integration Points

**How the pieces fit:**

1. **Index building flow:**
   - User runs `uv run build_index.py`
   - Downloads handbook → cleans it → `split_into_rules()` → embeds each passage → stores in Chroma
   - Result: `chroma_data/` directory with 12 embedded passages

2. **Question answering flow:**
   - User sends question via CLI or web UI
   - `handler.py` calls `search(question)` → returns 5 passages with scores
   - Handler builds context from passages, calls Gemini
   - Handler calls `found_rule_ids(reply, passages)` → filters to real citations
   - Shows reply, citations, and confidence level to user

3. **Testing flow:**
   - Unit tests use fake embedder and ephemeral Chroma collection (no API key needed)
   - Integration tests use real Gemini embedding and persistent index
   - Live test (optional) verifies end-to-end with real data

---

## Validation Steps

After implementing all three functions:

1. **Unit tests:** `uv run pytest tests/test_module2.py` - all pass except live test
2. **Build index:** `uv run build_index.py` - should end with "Rules indexed: 12"
3. **Real question:** `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
4. **Made-up rule:** `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show no citations for FIN-099
5. **Code quality:** `uv run check.py` - all checks pass

All five must succeed with real output before the module is complete.
