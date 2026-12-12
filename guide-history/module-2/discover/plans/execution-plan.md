# Execution Plan - Module 2: RAG over the Handbook

## Files to Change (in order)

### 1. `build_index.py`
**Function to implement:** `split_into_rules(text: str) -> list[dict]`

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the markdown text
- For each match, extract the rule_id (group 1) and title (group 2)
- Calculate where this rule's text starts (after the heading) and ends (at the next heading or end of text)
- Extract the text slice, strip whitespace, and build the full_content string
- Return a list of dicts with rule_id, title, text, and full_content

**Why this order:** The index builder must work before we can test searching.

---

### 2. `handbook_search.py`
**Functions to implement:** `search(question: str) -> List[dict]` and `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**Changes for `search()`:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with the vector, requesting TOP_K results
- For each result, calculate score as `max(0, min(1, 1 - distance))`
- Build result dicts with rule_id, title, text, source from metadata, plus score
- Return the list sorted by score descending (best first)

**Changes for `found_rule_ids()`:**
- Use `RULE_ID.findall()` to extract all IDs from the reply text
- Build a set of valid IDs from the passages list
- Filter the reply's IDs to keep only those in the valid set
- Preserve first-mention order and remove duplicates
- Return the filtered list

**Why this order:** These functions work together - search finds passages, found_rule_ids filters the citations.

---

## Tests to Run

### During development:
- `uv run pytest tests/test_module2.py -v` - Run all unit tests (the live test will be skipped without RUN_LIVE=1)

### Final verification:
1. `uv run pytest tests/test_module2.py` - All tests pass except live test skipped
2. `uv run build_index.py` - Ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - Cites FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - No FIN-099 in citations
5. `uv run check.py` - All checks pass

---

## What We Will NOT Do

1. **Not changing the given functions** - `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in build_index.py stay as-is
2. **Not changing the helper functions** - `open_collection()` and `embed_question()` in handbook_search.py stay as-is
3. **Not changing handler.py** - The integration logic is already complete
4. **Not changing tests/test_module2.py** - It's locked; any extra tests go in a new file
5. **Not changing the dependencies** - chromadb stays at 1.5.9 as pinned in pyproject.toml
6. **Not adding new features** - Just the three required functions, nothing extra

---

## Work Summary

This is **one unit of work** with **three functions** to implement:
- 1 function in `build_index.py` for parsing
- 2 functions in `handbook_search.py` for searching and filtering

Total files modified: **2 files**
Total functions implemented: **3 functions**
