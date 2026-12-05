# Test Report - Module 2: RAG over the handbook

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** 6 passed, 1 skipped in 1.37s

All unit tests passed:
- `test_the_handbook_splits_into_its_12_rules` - Verified 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text` - Verified FIN-001 has correct boundaries
- `test_the_closest_rule_comes_first` - Verified search returns best match first
- `test_passages_are_best_first_with_all_their_fields` - Verified score ordering and fields
- `test_only_rule_ids_the_search_found_are_kept` - Verified citation filtering
- `test_a_made_up_rule_is_never_shown_as_a_source` - Verified end-to-end filtering
- `test_live_the_meal_question_finds_fin_001` - SKIPPED (requires RUN_LIVE=1)

---

## Index Building

**Command:** `uv run build_index.py`

**Result:** SUCCESS

Final output:
```
  - Rules indexed: 12
```

The index was built successfully with all 12 handbook rules embedded and stored in ChromaDB.

---

## Real Question Tests

### Test 1: Valid question about meal limits

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** SUCCESS

The reply correctly cited FIN-001:
```json
{
  "reply": "Your meal limit depends on your grade, as set out in HR-017 (FIN-001):\n\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.72
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.72
  }
}
```

**Verification:** ✓ Reply mentions FIN-001, citations list contains only FIN-001

---

### Test 2: Question about non-existent rule

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** SUCCESS

The reply correctly stated the rule is not covered, with NO citations for FIN-099:
```json
{
  "reply": "The provided handbook passages do not cover rule FIN-099. Please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Verification:** ✓ No citations field present (since no valid rules were cited)

---

## Code Quality Check

**Command:** `uv run check.py`

**Result:** 8/8 checks passed

All checks passed:
- ✓ All .env settings have values
- ✓ GET / returns the chat page
- ✓ GET /api/employees returns staff list
- ✓ POST /api/chat returns reply, steps, usage
- ✓ Gemini answers test question
- ✓ LangSmith tracing is configured
- ✓ handle() returns a reply
- ✓ Handbook index exists

---

## Summary

All validation criteria met:
1. ✓ Unit tests: 6 passed, 1 skipped
2. ✓ Index build: "Rules indexed: 12"
3. ✓ Meal question: cites FIN-001 correctly
4. ✓ FIN-099 question: no citation for non-existent rule
5. ✓ Code quality: 8/8 checks passed

The three functions work correctly:
- `split_into_rules()` parses 12 rules with correct boundaries
- `search()` returns passages with scores from 0 to 1, best-first
- `found_rule_ids()` filters out made-up rule IDs like FIN-099
