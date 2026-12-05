# Code Generation Plan - Module 2: RAG over the handbook

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text boundaries: from end of heading line to start of next heading
- [x] Extract and strip the text for each rule
- [x] Build dict with rule_id, title, text, and full_content = f"{rule_id} {title}\n\n{text}"
- [x] Return list of rule dicts in handbook order

**Why this structure:** We iterate through matches and pair each one with the next to find boundaries. The last rule extends to the end of the file. This ensures no rule swallows another.

---

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract ids, distances, and metadatas from the result dict
- [x] Build passage list: iterate through results, create dict with metadata fields
- [x] Calculate score for each passage: `max(0.0, min(1.0, 1 - distance))`
- [x] Add score to each passage dict
- [x] Return the list of passages (already in best-first order from Chroma)

**Why this structure:** Chroma's query returns parallel lists (ids[0] corresponds to distances[0] and metadatas[0]). We zip them together and add the computed score. Chroma already sorts by distance, so we don't need to re-sort.

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Build a set of found rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Create empty result list and seen set for tracking
- [x] Iterate through reply IDs in order
- [x] For each ID, check if it's in found set and not already seen
- [x] If valid, add to result list and mark as seen
- [x] Return the filtered list

**Why this structure:** We preserve the order IDs appear in the reply (narrative flow) while filtering to only those the search found. The seen set prevents duplicates if the reply mentions the same rule twice.

---

## Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py -v` to verify all unit tests pass
- [x] Check that exactly 7 tests pass and 1 is skipped (the live test)
- [x] Verify test output shows all assertions pass

---

## Step 5: Build the index
- [x] Run `uv run build_index.py` to create the vector index
- [x] Verify it downloads/uses the handbook
- [x] Confirm it outputs "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

---

## Step 6: Test with real questions
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply cites FIN-001
- [x] Confirm citations list shows only FIN-001 (or other rules mentioned in reply)
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099 (since it doesn't exist)

---

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass (no errors reported)

---

## Technical Details

**For split_into_rules():**
```python
# Pattern is already given: RULE_ID_PATTERN = re.compile(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*')
# Use finditer to get match objects with positions
# matches = list(RULE_ID_PATTERN.finditer(text))
# For each match i, text runs from match[i].end() to match[i+1].start() (or end of string)
```

**For search():**
```python
# Chroma query returns: {'ids': [[...]], 'distances': [[...]], 'metadatas': [[...]]}
# Note the double nesting - results are in [0] index
# Score formula: max(0.0, min(1.0, 1 - distance))
# Cosine distance: 0 = identical (score 1.0), 2 = opposite (score 0.0)
```

**For found_rule_ids():**
```python
# RULE_ID pattern already defined: re.compile(r"\b[A-Z]+-\d{3}\b")
# Use findall to get list of all matches in reply
# Filter to only those in {p["rule_id"] for p in passages}
# Track seen IDs to avoid duplicates while preserving order
```

---

## Validation Criteria

After completing all steps, verify:

1. ✓ All unit tests pass (7 passed, 1 skipped)
2. ✓ Index build shows "Rules indexed: 12"
3. ✓ Meal question cites FIN-001 correctly
4. ✓ FIN-099 question shows no citation for non-existent rule
5. ✓ Code quality checks all pass

If any validation fails, debug and fix before proceeding to the Finish stage.
