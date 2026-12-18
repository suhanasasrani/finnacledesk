# Execution Plan - Module 2: RAG over the Handbook

## Files to Change

### 1. `build_index.py` - Implement split_into_rules()

**Current state:** The function body contains only `raise NotImplementedError("Module 2: fill in split_into_rules()")`.

**Changes needed:**
- Use the given `RULE_ID_PATTERN` to find all rule headings in the text
- Extract rule_id and title from each match
- Determine where each rule's text starts (after the heading) and ends (at the next heading or end of file)
- Build a list of dicts with rule_id, title, text, and full_content
- Return the list in handbook order

**Lines affected:** Approximately lines 54-62 (the function body only; the pattern and signature stay unchanged)

### 2. `handbook_search.py` - Implement search()

**Current state:** The function body contains only `raise NotImplementedError("Module 2: fill in search()")`.

**Changes needed:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with the question vector, requesting TOP_K results
- Extract ids, distances, and metadatas from the query result
- For each result, calculate score as 1 - distance (clamped to [0, 1])
- Build passage dicts with rule_id, title, text, source, and score
- Return the list ordered by score, highest first

**Lines affected:** Approximately lines 59-67 (the function body only; helpers and constants stay unchanged)

### 3. `handbook_search.py` - Implement found_rule_ids()

**Current state:** The function body contains only `raise NotImplementedError("Module 2: fill in found_rule_ids()")`.

**Changes needed:**
- Build a set of rule IDs from the passages list
- Use the RULE_ID regex to find all rule ID mentions in the reply text
- Filter to keep only IDs that are in the passages set
- Deduplicate while preserving first-mention order
- Return the filtered list

**Lines affected:** Approximately lines 71-77 (the function body only; the RULE_ID pattern stays unchanged)

## Tests to Run

### Automated tests (already exist)

1. **`tests/test_module2.py`** - Run with `.\.venv\Scripts\python.exe -m pytest tests/test_module2.py`
   - `test_the_handbook_splits_into_its_12_rules` - Checks 12 rules with valid IDs
   - `test_each_rule_has_its_id_title_and_text` - Checks FIN-001 has correct title, text, boundaries
   - `test_the_closest_rule_comes_first` - Checks best match appears first with high score
   - `test_passages_are_best_first_with_all_their_fields` - Checks ordering, score range, fields
   - `test_only_rule_ids_the_search_found_are_kept` - Checks filtering of made-up IDs
   - `test_a_made_up_rule_is_never_shown_as_a_source` - Checks end-to-end handler behavior
   - `test_live_the_meal_question_finds_fin_001` - (skipped unless RUN_LIVE=1) Real search test

2. **`build_index.py`** - Run with `.\.venv\Scripts\python.exe build_index.py`
   - Should download/load handbook, split into 12 rules, embed them, store in Chroma
   - Should end with output: "Rules indexed: 12"

3. **`check.py`** - Run with `.\.venv\Scripts\python.exe check.py`
   - Validates complete setup including handbook search
   - All 7 checks should pass

### Manual verification

4. **CLI test with real rule** - Run `.\.venv\Scripts\python.exe ask.py "What is my meal limit?" --as E012`
   - Should return a reply mentioning FIN-001
   - Citations should list FIN-001 (and possibly other meal-related rules)
   - Should NOT list any rule ID that doesn't appear in the reply

5. **CLI test with made-up rule** - Run `.\.venv\Scripts\python.exe ask.py "What does rule FIN-099 say?" --as E012`
   - Should return a reply saying the rule isn't covered or not found
   - Citations should be empty or not include FIN-099 (since it doesn't exist in the handbook)

## What This Plan Does NOT Include

- **No changes to given helpers:** The `open_collection()` and `embed_question()` functions in `handbook_search.py` remain unchanged
- **No changes to indexing infrastructure:** The download, `clean_markdown()`, `embed_passages()`, and `build_index()` functions in `build_index.py` remain unchanged
- **No changes to handler:** The `handler.py` file remains unchanged (it already integrates the three functions)
- **No changes to tests:** The locked test file `tests/test_module2.py` is not modified
- **No changes to server or UI:** The `main.py`, `ui/` files remain unchanged
- **No new dependencies:** All required libraries (chromadb, google-genai, httpx) are already in pyproject.toml
- **No .env changes:** The environment file already has GEMINI_API_KEY and LANGSMITH_API_KEY
- **No changes to Chroma settings:** The collection uses cosine distance and HNSW indexing as already configured

## Implementation Order

### Part 1: split_into_rules (build_index.py)
1. Use `RULE_ID_PATTERN.finditer()` to find all heading matches
2. Convert matches to a list to get positions
3. For each match, extract rule_id and title from groups
4. Calculate text start (after the heading) and end (next heading or EOF)
5. Extract and trim the text
6. Build full_content string
7. Append dict to results list
8. Return the complete list

### Part 2: search (handbook_search.py)
1. Call embed_question() to get question vector
2. Call open_collection() to get Chroma collection
3. Query collection with n_results=TOP_K
4. Extract ids, distances, metadatas from results
5. For each result index:
   - Get metadata dict
   - Calculate score = max(0, min(1, 1 - distance))
   - Build passage dict
6. Return the passages list (already in best-first order from Chroma)

### Part 3: found_rule_ids (handbook_search.py)
1. Build a set of rule IDs from passages
2. Use RULE_ID.findall() to get all matches in reply
3. Track seen IDs to deduplicate
4. For each match, if in passages set and not seen, add to result
5. Return the filtered list

The three functions are independent - they can be implemented in any order, though split_into_rules must work before you can build the index and test search.

## Why This Order

We build the foundation first (splitting), then the search (which needs an index), then the filtering (which needs both search results and Gemini replies to test). Each piece can be tested independently before integration testing with the CLI.
