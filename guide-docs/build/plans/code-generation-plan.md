# Code Generation Plan - Module 2: RAG over the Handbook

## Implementation Steps

### Part 1: split_into_rules() in build_index.py

#### Step 1: Find all rule headings using the pattern
- [x] Use `RULE_ID_PATTERN.finditer(text)` to get all matches
- [x] Convert the iterator to a list so we can access matches by index
- [x] This gives us the position and groups (rule_id, title) for each rule heading

#### Step 2: Initialize the results list
- [x] Create an empty list `rules = []` to hold the rule dicts
- [x] We'll build one dict per match and append them

#### Step 3: Iterate through matches to build each rule
- [x] For each match index `i`, extract rule_id from group 1 and title from group 2
- [x] Determine where the rule text starts: `match.end()` (right after the heading line)
- [x] Determine where the rule text ends:
  - If there's a next match (i+1), end at `matches[i+1].start()` (start of next heading)
  - Otherwise, end at `len(text)` (end of file for the last rule)
- [x] Extract the text slice: `text[start:end]`
- [x] Trim leading/trailing whitespace with `.strip()`

#### Step 4: Build the full_content and dict
- [x] Create `full_content = f"{rule_id} {title}\n\n{text}"`
- [x] Build the dict with keys: `rule_id`, `title`, `text`, `full_content`
- [x] Append the dict to the rules list

#### Step 5: Return the complete list
- [x] After processing all matches, return the rules list
- [x] The list is in handbook order (matches are found left-to-right)

### Part 2: search() in handbook_search.py

#### Step 6: Get the question vector
- [x] Call `query_vector = embed_question(question)` to convert the question to a vector
- [x] This uses Gemini's embedding API with RETRIEVAL_QUERY task type

#### Step 7: Open the Chroma collection
- [x] Call `collection = open_collection()` to get the index
- [x] This handles the Windows file limit fix and opens the persistent collection

#### Step 8: Query the collection
- [x] Call `collection.query(query_embeddings=[query_vector], n_results=TOP_K)`
- [x] Store the result - it's a dict with keys `ids`, `distances`, `metadatas`
- [x] Each key holds a list of lists (one inner list per query; we have 1 query)

#### Step 9: Extract the results from nested lists
- [x] Get `ids = results['ids'][0]` (first query's IDs)
- [x] Get `distances = results['distances'][0]` (first query's distances)
- [x] Get `metadatas = results['metadatas'][0]` (first query's metadata dicts)
- [x] All three lists have the same length (TOP_K or fewer results)

#### Step 10: Build the passages list
- [x] Create an empty list `passages = []`
- [x] For each index `i` in `range(len(ids))`:
  - Get the metadata dict: `meta = metadatas[i]`
  - Calculate score: `score = max(0, min(1, 1 - distances[i]))`
  - Build passage dict with: `rule_id`, `title`, `text`, `source` (all from meta), and `score`
  - Append to passages
- [x] Return the passages list (already ordered best-first by Chroma)

### Part 3: found_rule_ids() in handbook_search.py

#### Step 11: Build a set of found rule IDs
- [x] Extract rule IDs from passages: `found = {p['rule_id'] for p in passages}`
- [x] This is the set of IDs the search actually found

#### Step 12: Find all rule ID mentions in the reply
- [x] Use `RULE_ID.findall(reply)` to get all matches in the reply text
- [x] The RULE_ID pattern `\b[A-Z]+-\d{3}\b` matches any ID format (FIN-001, AUTO-001, etc.)

#### Step 13: Filter and deduplicate
- [x] Create an empty list `result = []` for the filtered IDs
- [x] Create an empty set `seen = set()` to track IDs already added
- [x] For each ID in the findall matches:
  - Check if it's in the found set AND not in the seen set
  - If both conditions are true, add to result and mark as seen
- [x] This preserves first-mention order and removes duplicates

#### Step 14: Return the filtered list
- [x] Return the result list
- [x] This contains only IDs that both: the reply mentions AND the search found

## Key Implementation Notes

**Pattern usage:** Both functions use pre-defined patterns. `split_into_rules()` uses `RULE_ID_PATTERN` to find headings; `found_rule_ids()` uses `RULE_ID` to find mentions in text. Never redefine these patterns.

**Chroma query result structure:** The query returns nested lists because it supports batch queries. We always pass one query, so we extract `[0]` from each result list to get our single query's results.

**Score calculation:** Cosine distance in Chroma is 0 for identical vectors, 1 for orthogonal, up to 2 for opposite directions. We convert to an intuitive score where 1 = perfect match, 0 = no match. The clamp handles any edge cases.

**Text boundaries:** The slice `text[match.end():next_match.start()]` captures everything between headings, including blank lines and formatting. The `.strip()` removes leading/trailing whitespace but preserves internal structure.

**No AI calls in found_rule_ids():** This is pure Python - regex and set operations. No calls to Gemini, no embeddings. It's fast and deterministic.

**Order preservation:** `found_rule_ids()` preserves the order IDs appear in the reply, not the order they appear in passages. If the reply says "See FIN-003 and FIN-001", the result is `["FIN-003", "FIN-001"]` even if search ranked FIN-001 higher.

## Files Changed

- `build_index.py` - Add split_into_rules implementation (~15-20 lines)
- `handbook_search.py` - Add search implementation (~10-15 lines) and found_rule_ids implementation (~10 lines)

## No Changes To

- The RULE_ID_PATTERN and RULE_ID constants
- The function signatures (parameters and return types)
- The given helper functions (open_collection, embed_question, clean_markdown, embed_passages, build_index)
- Any other files in the project
