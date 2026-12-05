# Requirements - Module 2: RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company handbook instead of from Gemini's training data. The desk must retrieve relevant handbook rules, give them to Gemini as context, and show only verified sources—never citing rule IDs that Gemini invents.

## Functional Requirements

### FR1: Split the handbook into searchable passages
**What:** Parse the handbook markdown into one passage per rule (12 rules total), each containing:
- `rule_id`: The rule identifier (e.g., "FIN-001")  
- `title`: The rule title (e.g., "Meals")  
- `text`: The rule's content, from after the heading to before the next heading  
- `full_content`: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Why:** Each rule becomes a searchable unit. The vector database embeds these passages so questions can find the most relevant rules by meaning, not just keywords.

**How it works:** Use the given `RULE_ID_PATTERN` regex (`### \*\*([A-Z]+-\d{3}) (.+?)\*\*`) to find headings. Extract the rule_id from group 1 and title from group 2. The text runs from after the heading line to just before the next heading (or end of file), with whitespace trimmed.

**Tested by:** `test_module2.py::test_the_handbook_splits_into_its_12_rules` checks we get 12 rules with valid IDs, and `test_module2.py::test_each_rule_has_its_id_title_and_text` verifies FIN-001 has "Meals" as title, "2,500" in its text, and no mention of FIN-003 (proving rules don't overlap).

---

### FR2: Search the handbook by semantic similarity
**What:** Given a question, return the TOP_K (5) most relevant passages from the index, ordered best-match-first, each with:
- All metadata fields: `rule_id`, `title`, `text`, `source`  
- `score`: A number from 0 to 1 showing how well the passage matches

**Why:** This is retrieval-augmented generation (RAG). Instead of Gemini guessing from memory, we find the actual handbook rules that answer the question. The score helps the handler decide confidence levels (verified if ≥0.7, partial if lower).

**How it works:** 
1. Turn the question into a vector using `embed_question()` (Gemini's embedding model with RETRIEVAL_QUERY task type)
2. Open the Chroma collection using `open_collection()`  
3. Query the collection for the TOP_K nearest vectors by cosine distance  
4. Convert distances to scores: `score = max(0, min(1, 1 - distance))` (distance 0 = identical vectors = score 1; distance 2 = opposite vectors = score 0)
5. Return passages sorted best-first with all metadata plus the score

**Tested by:** `test_module2.py::test_the_closest_rule_comes_first` uses a fake embedder that points at FIN-003, verifying it comes first with score > 0.99. `test_module2.py::test_passages_are_best_first_with_all_their_fields` checks scores are descending, all between 0 and 1, and all required fields are present.

---

### FR3: Filter citations to only rules the search found
**What:** Given Gemini's reply and the search passages, return a list of rule IDs that:
- Appear in the reply (using the pattern `\b[A-Z]+-\d{3}\b`)  
- Were actually in the passages the search returned (not invented by Gemini)  
- Are in the order the reply first mentions them (preserving narrative flow)

**Why:** This is a guardrail. Language models sometimes "hallucinate" citations that sound plausible but don't exist. A finance team checking an answer must only see real handbook rules. If Gemini says "see FIN-099" but no such rule exists or wasn't found by the search, we never show it as a source.

**How it works:** 
1. Extract all rule IDs from the reply using `RULE_ID` regex  
2. Build a set of rule IDs that were in the passages  
3. Keep only reply IDs that are in the found set, preserving first-mention order (using a seen-set to avoid duplicates)  
4. Return the filtered list (empty if no valid matches)

**Tested by:** `test_module2.py::test_only_rule_ids_the_search_found_are_kept` verifies that when the reply mentions "FIN-099 and FIN-001" but passages only contain FIN-001 and FIN-003, only FIN-001 is returned. `test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` does an end-to-end test where Gemini mentions both FIN-001 (real) and FIN-099 (fake), and only FIN-001 appears in citations.

---

## Guardrails

**G1: No hallucinated sources**  
**What must never happen:** A made-up rule ID (like FIN-099) must never appear in the citations list shown to users.  
**How code enforces it:** The `found_rule_ids()` function acts as a filter. Even if Gemini's reply mentions FIN-099, we cross-check against the passages the search returned. Since FIN-099 wasn't found, it's excluded. The handler only shows citations for IDs that pass this filter.  
**Verified by:** Test `test_a_made_up_rule_is_never_shown_as_a_source` where FIN-099 appears in the reply but not in citations.

**G2: No rule text overlap**  
**What must never happen:** One rule must not include the next rule's content, which would give Gemini the wrong context.  
**How code enforces it:** When splitting, each rule's text ends just before the next heading. The regex finds all headings, and we slice the text between consecutive headings.  
**Verified by:** Test `test_each_rule_has_its_id_title_and_text` checks that FIN-001's text doesn't contain "FIN-003", proving boundaries are correct.

**G3: Accurate scores**  
**What must never happen:** Scores must reflect actual similarity, not estimates or placeholders.  
**How code enforces it:** We calculate `1 - distance` using the actual cosine distance Chroma returns, clamping to [0,1]. No hardcoded or estimated values.  
**Verified by:** Test `test_the_closest_rule_comes_first` checks that an exact vector match has score > 0.99, and `test_passages_are_best_first_with_all_their_fields` verifies scores are between 0 and 1 and in descending order.

---

## Testing Strategy

**Unit tests (all in `test_module2.py`):**
- Handbook parsing: 12 rules, each with correct boundaries
- Search: passages ordered by score, with all required fields  
- Citation filtering: only real rule IDs, in reply order

**Integration test:**
- `uv run build_index.py` → must end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` → must cite FIN-001  
- `uv run ask.py "What does rule FIN-099 say?" --as E012` → must show no citation for FIN-099

**Live test (skipped without RUN_LIVE=1):**
- `test_live_the_meal_question_finds_fin_001` uses real API and index to verify "What is my meal limit?" finds FIN-001 in top 3 results

All tests must pass with real output quoted in the code-and-test-run stage checklist.
