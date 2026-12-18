# Requirements - Module 2: RAG over the Handbook

## Goal

Implement retrieval-augmented generation (RAG) so FinnacleDesk answers Finance questions from the company handbook instead of Gemini's memory. The desk must find the most relevant handbook rules, give them to Gemini as context, and show only verified sources - never made-up rule IDs like FIN-099 that Gemini might hallucinate.

This builds trust: the finance team can check every answer against the actual rules because citations are guaranteed to be real.

## Functional Requirements

### FR1: Parse the handbook into individual rules (split_into_rules)

The function takes the cleaned handbook text and splits it into one passage per rule. Each rule starts with a heading that matches the pattern `### **[RULE-ID] Title**`, for example `### **FIN-001 Meals**`.

The rule's text runs from the end of its heading line to the start of the next heading (another line starting with `###`), or to the end of the file for the last rule. This ensures FIN-001's text doesn't include FIN-003's content - each rule is a clean, independent passage.

The function returns a list of dicts, in handbook order, each with:
- `rule_id`: the rule identifier (e.g., "FIN-001")
- `title`: the rule title (e.g., "Meals")
- `text`: the rule's content, with leading/trailing spaces trimmed
- `full_content`: `f"{rule_id} {title}\n\n{text}"` - this is what gets embedded as a vector

**How tested:** `test_the_handbook_splits_into_its_12_rules` checks we get 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text` checks FIN-001 has title "Meals", contains "2,500" (the limits), and doesn't contain "FIN-003" (the next rule).

**Why this matters:** Each rule becomes one vector in the index. Clean boundaries mean search results are precise - when you find FIN-001, you get just the meal policy, not unrelated text.

### FR2: Search for the most relevant passages (search)

The function takes a question string and returns the TOP_K (5) handbook passages most similar to the question, ordered best match first.

The process:
1. Convert the question to a vector using `embed_question()` (which calls Gemini's embedding API with RETRIEVAL_QUERY task type)
2. Open the Chroma collection using `open_collection()`
3. Query the collection with the question vector
4. For each result, calculate the score as `1 - distance`, clamped to the range [0, 1]
5. Build a list of passage dicts, each with `rule_id`, `title`, `text`, `source` (from metadata), and `score`
6. Return the list ordered by score, highest first

A score of 1.0 means the passage vector points in the same direction as the question (perfect match). A score of 0.0 means opposite directions (no match).

**How tested:** `test_the_closest_rule_comes_first` checks that with a fake embedder pointing at FIN-003, that rule appears first with score > 0.99. `test_passages_are_best_first_with_all_their_fields` checks scores descend, stay in [0, 1], and each passage has all required fields.

**Why this matters:** This is the core of RAG - finding the right context to give Gemini. Good search means accurate answers; bad search means Gemini answers from memory (unreliable) or says "not covered" (unhelpful).

### FR3: Filter citations to verified rule IDs (found_rule_ids)

The function takes Gemini's reply text and the list of passages the search found, and returns the rule IDs that meet both conditions:
1. The reply mentions the ID (matches pattern `\b[A-Z]+-\d{3}\b`)
2. The search actually found that ID (it's in the passages list)

The result is a deduplicated list in the order the reply first mentions each ID. If the reply mentions "FIN-001" three times and "FIN-003" once, the result is `["FIN-001", "FIN-003"]`.

Rule IDs the search didn't find are dropped: if the reply mentions "FIN-099" but the search only found FIN-001 and FIN-003, FIN-099 is excluded.

This is plain Python - no AI call, just regex and list operations.

**How tested:** `test_only_rule_ids_the_search_found_are_kept` checks that when passages have FIN-001 and FIN-003, and the reply mentions "FIN-099 and FIN-001", only FIN-001 is returned. `test_a_made_up_rule_is_never_shown_as_a_source` checks end-to-end that FIN-099 doesn't appear in the handler's citations even though Gemini mentioned it.

**Why this matters:** Gemini sometimes hallucinates rule IDs that sound plausible but don't exist. Showing FIN-099 as a source when it's not in the handbook would break trust and confuse the finance team. This filter is a critical guardrail.

## Guardrails

### GR1: Rule boundaries must be clean

A rule's text must stop exactly at the next heading. If FIN-001's text runs past the start of FIN-003, then searching for "meal limit" returns a passage that includes submission deadline rules - wrong context leads to wrong answers.

**How enforced:** The `split_into_rules()` function uses `finditer()` to locate all heading positions, then slices the text between consecutive headings. The test verifies FIN-001's text doesn't contain "FIN-003".

### GR2: Scores must be comparable and intuitive

Scores range from 0 to 1, where 1 means "perfect match" and 0 means "no match at all". This makes the handler's confidence logic work: a score of 0.7 or more is "verified", below that is "partial".

**How enforced:** The search() function calculates `score = max(0, min(1, 1 - distance))`. The clamp handles any edge cases where distance might be negative or > 1 (though cosine distance is normally [0, 2]).

### GR3: Never show a made-up citation

A made-up rule ID like FIN-099 must never appear in the citations list, even if Gemini's reply mentions it. The user must be able to click any citation and find the actual handbook rule.

**How enforced:** The `found_rule_ids()` function builds a set of rule IDs from the passages, then filters the reply's mentions to keep only IDs in that set. No search result = no citation.

**Test:** The end-to-end test has Gemini return "See also FIN-099" when only FIN-001 was found. The handler's response has citations: ["FIN-001"], not ["FIN-001", "FIN-099"].

### GR4: No duplicate citations

If the reply mentions FIN-001 three times, the citations list includes it once. Repeating the same citation doesn't add information and clutters the UI.

**How enforced:** The function tracks IDs already seen as it iterates through regex matches, adding each ID only on its first occurrence.

## What This Module Does Not Do

- **No conversation history:** Still one question at a time (multi-turn is for Module 3).
- **No caching:** Each search embeds the question fresh (caching is for optimization later).
- **No reranking:** The passages are shown in Chroma's order (cosine similarity only).
- **No query expansion:** The question goes to the embedder as-is (no rephrasing or multiple queries).
- **No fallback search:** If Chroma returns nothing (shouldn't happen with TOP_K=5 on a 12-rule index), we return an empty list.
- **No changes to other files:** Only `split_into_rules()`, `search()`, and `found_rule_ids()` change. The download, embedding, storage, and handler stay as they are.

## Three Functions, One Goal

1. **split_into_rules:** Handbook text → structured passages (one per rule)
2. **search:** Question → most relevant passages (by vector similarity)
3. **found_rule_ids:** Reply + passages → verified citations (no hallucinations)

Together, these implement RAG: retrieve the right context, augment Gemini's prompt with it, and generate an answer we can trust because every citation is real.
