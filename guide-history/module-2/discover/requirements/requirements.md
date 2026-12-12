# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only the rules that were actually found as sources. This ensures the Finance team can verify every answer against the real handbook.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** `split_into_rules()` must split the handbook markdown into 12 separate rule passages.

**How:** Use the given `RULE_ID_PATTERN` regex (`### \*\*([A-Z]+-\d{3}) (.+?)\*\*`) to find each rule heading. For each match, extract:
- `rule_id`: The ID from group 1 (e.g., "FIN-001")
- `title`: The title from group 2 (e.g., "Meals")
- `text`: Everything from the heading up to (but not including) the next heading or end of file, with leading/trailing whitespace stripped
- `full_content`: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** Test suite checks that 12 rules are extracted, FIN-001 has title "Meals", its text contains "2,500", and FIN-003 is not in FIN-001's text (proving rules don't overlap).

---

### FR2: Find the most relevant rules by vector similarity
**What:** `search()` must return the TOP_K (5) handbook passages most relevant to a question, ranked best first.

**How:** 
1. Convert the question to a vector using the given `embed_question()` (Gemini embeddings with RETRIEVAL_QUERY task type)
2. Query the ChromaDB collection (opened with given `open_collection()`) using cosine distance
3. Convert each passage's distance to a similarity score: `score = 1 - distance`, clamped to range [0, 1]
4. Return passages as dicts with fields: `rule_id`, `title`, `text`, `source` (from metadata), and `score`

**Test:** With a fake index where question vector [0.05, 1.0, 0.0] is closest to FIN-003 vector [0.0, 1.0, 0.0], search returns FIN-003 first with score > 0.99. All scores are between 0 and 1, and passages are sorted best-first.

---

### FR3: Show only rule IDs that were actually found
**What:** `found_rule_ids()` must extract rule IDs from Gemini's reply, keeping only IDs that appear in the search results, in the order the reply first mentions them.

**How:**
1. Use the given `RULE_ID` regex (`\b[A-Z]+-\d{3}\b`) to find all rule IDs in the reply text
2. Build a set of rule IDs from the passages parameter (the search results)
3. Filter the reply's IDs to keep only those in the search results
4. Return them in first-mention order, with each ID appearing at most once

**Test:** When reply says "Per FIN-099 and FIN-001, meals are covered (FIN-001)" but search only found [FIN-001, FIN-003], the function returns ["FIN-001"]. FIN-099 is excluded because it wasn't found.

---

## Guardrails

**G1: Never show a made-up rule ID as a source**
- **What must never happen:** A rule ID that Gemini invents (like FIN-099 when no such rule exists) must never appear in the citations list.
- **How code enforces it:** `found_rule_ids()` filters the reply's IDs against the actual search results. Only IDs in `passages` are returned. The handler uses this filtered list to build citations.
- **Test:** Ask "What does rule FIN-099 say?" The reply may mention FIN-099, but the citations list will be empty or contain only real rules.

**G2: Rules must not overlap in text**
- **What must never happen:** One rule's text must not include the next rule's heading or content.
- **How code enforces it:** `split_into_rules()` stops each rule's text at the start of the next heading (the next match of `RULE_ID_PATTERN`), or at the end of the handbook for the last rule.
- **Test:** FIN-001's text contains its own content ("2,500") but not FIN-003's ID or content.

**G3: Similarity scores must be valid**
- **What must never happen:** A passage's score must never be outside the range [0, 1], even if ChromaDB returns unusual distance values due to floating-point precision.
- **How code enforces it:** The score calculation `max(0, min(1, 1 - distance))` clamps the result to [0, 1].
- **Test:** All returned passages have `0.0 <= score <= 1.0`.

---

## How Requirements Will Be Tested

1. **Unit tests** (`uv run pytest tests/test_module2.py`): Tests each function with the saved handbook, a fake embedder, and a throwaway index. No API key needed.

2. **Index building** (`uv run build_index.py`): Must end with "Rules indexed: 12", confirming all rules were parsed and stored.

3. **Live meal question** (`uv run ask.py "What is my meal limit?" --as E012`): Must cite FIN-001 (the meals rule), and citations must contain only rules the reply actually names.

4. **Made-up rule rejection** (`uv run ask.py "What does rule FIN-099 say?" --as E012`): Citations must not include FIN-099 (it doesn't exist in the handbook).

5. **Code quality** (`uv run check.py`): All checks must pass (no keys in code, correct dependencies, etc.).
