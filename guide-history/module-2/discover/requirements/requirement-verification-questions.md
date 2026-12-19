# Requirement Verification Questions - Module 2

Please answer these questions to help define the requirements for the three RAG functions. Each question affects what the functions do.

---

## Question 1: Rule text boundaries

Each rule in the handbook starts with a heading like "### **FIN-001 Meals**". Where should a rule's text end?

**Options:**
- A. At the next heading that starts with ### ✓ **Recommended**
- B. At the end of the next paragraph after the heading
- C. At the next blank line
- D. At the end of the file (each rule includes all following rules)
- E. Other (please describe)

**Why recommended:** The task rules say "A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one." This ensures FIN-001's text doesn't include FIN-003's content.

[Answer]:

A

## Question 2: Score calculation from Chroma distance

Chroma's query returns cosine distances. How should we convert these to scores from 0 to 1?

**Options:**
- A. score = 1 - distance, clamped to [0, 1] ✓ **Recommended**
- B. score = distance (use the raw distance)
- C. score = 1 / (1 + distance) (inverse distance)
- D. score = exp(-distance) (exponential decay)
- E. Other (please describe)

**Why recommended:** The task rules say "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1." A distance of 0 (identical vectors) gives score 1.0; a distance of 1 gives score 0.0.

[Answer]:

A

## Question 3: Search result ordering

When search() returns the TOP_K passages, in what order should they appear?

**Options:**
- A. Best match first (highest score first) ✓ **Recommended**
- B. Worst match first (lowest score first)
- C. Alphabetical by rule ID
- D. Order from the handbook
- E. Other (please describe)

**Why recommended:** The task says "the TOP_K closest passages, best first" and the test checks that "passages are best first" with scores in descending order.

[Answer]:

A

## Question 4: Handling made-up rule IDs

If Gemini's reply mentions "FIN-099" but the search only found FIN-001 and FIN-003, should FIN-099 appear in the citations?

**Options:**
- A. No, never return a rule ID the search didn't find ✓ **Recommended**
- B. Yes, include all rule IDs Gemini mentions
- C. Only if the rule ID looks valid (matches the pattern)
- D. Ask Gemini to verify the rule exists
- E. Other (please describe)

**Why recommended:** The task says "A rule ID that Gemini makes up, such as FIN-099, must never appear as a source" and "An ID the search didn't find is never returned." This prevents showing fake citations.

[Answer]:

A

## Question 5: Citation order in found_rule_ids()

When multiple rule IDs appear in Gemini's reply, in what order should found_rule_ids() return them?

**Options:**
- A. The order the reply first mentions each ID ✓ **Recommended**
- B. Alphabetical by rule ID
- C. Highest to lowest search score
- D. The order they appear in the handbook
- E. Other (please describe)

**Why recommended:** The task says "the rule IDs the reply names that the search found, in the order the reply first names them." This matches how humans read citations in text.

[Answer]:

A

## Question 6: Duplicate rule IDs in reply

If Gemini mentions "FIN-001" three times in the reply, how many times should it appear in the found_rule_ids() result?

**Options:**
- A. Once (deduplicated list) ✓ **Recommended**
- B. Three times (one per mention)
- C. Twice (first and last mention)
- D. Count the occurrences
- E. Other (please describe)

**Why recommended:** The function returns a list of rule IDs for citations. Showing FIN-001 three times would be redundant - each unique rule appears once, in the order first mentioned.

[Answer]:

A

## Assumptions

Based on the existing code and tests, I'm making these assumptions:

1. **Rule ID pattern:** The pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` matches headings like "### **FIN-001 Meals**" where group 1 is the rule ID (FIN-001) and group 2 is the title (Meals).

2. **Number of rules:** The handbook contains exactly 12 rules that match the pattern (the test expects 12 rules).

3. **Full content format:** Each rule's `full_content` field is `f"{rule_id} {title}\n\n{text}"` - this is what gets embedded into vectors.

4. **TOP_K value:** The search returns at most 5 passages (TOP_K = 5 is defined in handbook_search.py).

5. **Chroma query format:** Chroma's `query()` method returns results with `ids`, `distances`, and `metadatas` lists, all in the same order.

6. **Rule ID extraction:** To find rule IDs in the reply text, we use the RULE_ID pattern `\b[A-Z]+-\d{3}\b` which matches any sequence like FIN-001, AUTO-001, etc.

7. **Search metadata:** Each passage in Chroma has metadata with keys: `rule_id`, `title`, `text`, and `source`.

8. **Empty results:** If no passages are found (unlikely with TOP_K=5), search() returns an empty list.

9. **No AI calls in found_rule_ids():** This function uses plain Python string matching and list operations - no calls to Gemini or any AI model.

Please confirm these assumptions are correct, or let me know if any need changing.

---

**Please fill in [Answer]: for each question, then I'll write the requirements document.**
