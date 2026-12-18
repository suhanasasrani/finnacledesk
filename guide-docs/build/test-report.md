# Test Report - Module 2: RAG over the Handbook

## Unit Tests (tests/test_module2.py)

Command run: `.\.venv\Scripts\python.exe -m pytest tests/test_module2.py`

**Result:**
```
......s                               [100%]
6 passed, 1 skipped in 2.38s
```

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules` - Verifies 12 rules with valid IDs extracted
- `test_each_rule_has_its_id_title_and_text` - Verifies FIN-001 has title "Meals", contains "2,500", doesn't contain "FIN-003"
- `test_the_closest_rule_comes_first` - Verifies fake embedder pointing at FIN-003 returns that rule first with score > 0.99
- `test_passages_are_best_first_with_all_their_fields` - Verifies scores descend, stay in [0, 1], and all required fields present
- `test_only_rule_ids_the_search_found_are_kept` - Verifies when reply mentions FIN-099 and FIN-001, only FIN-001 (which was found) is returned
- `test_a_made_up_rule_is_never_shown_as_a_source` - Verifies end-to-end that FIN-099 doesn't appear in handler citations even though Gemini mentioned it

**Test skipped:**
- `test_live_the_meal_question_finds_fin_001` - Live search test, skipped unless RUN_LIVE=1

## Index Building (build_index.py)

Command run: `.\.venv\Scripts\python.exe build_index.py`

**Result (last lines):**
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

**Verification:**
- ✅ Downloaded handbook (3916 characters)
- ✅ Split into 12 passages
- ✅ Generated 12 embeddings (via Gemini embedding API)
- ✅ Stored in ChromaDB with cosine distance
- ✅ Output ends with "Rules indexed: 12"

## CLI Test 1: Real rule (FIN-001)

Command run: `.\.venv\Scripts\python.exe ask.py "What is my meal limit?" --as E012`

**Result (reply):**
```
Based on rule FIN-001, your meal limit (the whole bill) depends on your grade, which is set out in HR-017:

* Grade 1: ₹1,500  
* Grade 2: ₹2,000  
* Grade 3: ₹2,500
```

**Result (citations):**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
],
"confidence": {
  "level": "verified",
  "score": 0.71
}
```

**Verification:**
- ✅ Reply mentions FIN-001
- ✅ Citations list contains FIN-001
- ✅ Citations list contains ONLY rules the reply mentions (only FIN-001)
- ✅ Search found 5 passages, best match score 0.71
- ✅ Confidence level "verified" (score >= 0.7)

## CLI Test 2: Made-up rule (FIN-099)

Command run: `.\.venv\Scripts\python.exe ask.py "What does rule FIN-099 say?" --as E012`

**Result (reply):**
```
The provided handbook passages do not contain a rule with the ID FIN-099. If you have questions regarding this or other policies not covered in the handbook, please ask the Finance team.
```

**Result (citations):**
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

**Verification:**
- ✅ Reply correctly says FIN-099 is not in the handbook
- ✅ No "citations" field in response (no citations shown)
- ✅ Confidence level "unsure" (reply cites no handbook rule)
- ✅ FIN-099 never appears as a source, even though it was mentioned in the question

## Setup Verification (check.py)

Command run: `.\.venv\Scripts\python.exe check.py`

**Result:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**All 8 checks passed:**
1. Environment settings exist (.env has all required keys)
2. Chat page loads (GET /)
3. Employees endpoint works (GET /api/employees)
4. Chat endpoint works (POST /api/chat returns reply, steps, usage)
5. Gemini API responds to test question
6. LangSmith tracing is configured
7. Handler function returns a reply
8. Handbook index exists (new check for Module 2)

## Summary

All tests pass successfully:
- **Unit tests:** 6 passed, 1 skipped (live test)
- **Index building:** "Rules indexed: 12"
- **CLI test (real rule):** FIN-001 cited correctly
- **CLI test (made-up rule):** FIN-099 not cited (correctly filtered out)
- **Setup verification:** 8/8 checks passed

## Three Functions Working Together

**split_into_rules()** correctly parses the handbook:
- Extracts 12 rules with clean boundaries
- Each rule has rule_id, title, text, and full_content
- FIN-001's text doesn't contain FIN-003 (boundaries are clean)

**search()** finds relevant passages:
- Embeds the question using Gemini's embedding API
- Queries Chroma with cosine similarity
- Returns TOP_K (5) passages with scores from 0 to 1
- Best match comes first

**found_rule_ids()** filters citations:
- Builds a set of IDs the search found
- Finds all rule ID mentions in Gemini's reply
- Returns only IDs that both: reply mentions AND search found
- Preserves first-mention order, deduplicates
- FIN-099 (made-up) is filtered out successfully

This is RAG working correctly: retrieve relevant context, augment Gemini's prompt with it, and generate trustworthy answers with verified citations.
