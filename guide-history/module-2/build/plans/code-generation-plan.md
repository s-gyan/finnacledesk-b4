# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule heading positions
- [x] Store matches in a list to know start positions of all rules
- [x] Loop through matches with index to calculate text boundaries
- [x] For each rule: extract rule_id from group(1), title from group(2)
- [x] Calculate text start position (end of current match) and end position (start of next match, or end of text for last rule)
- [x] Extract text slice, strip leading/trailing whitespace
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the complete list of rule dicts

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Call `collection.query(query_embeddings=[vector], n_results=TOP_K)` 
- [x] Extract results: ids, distances, and metadatas from query response
- [x] Loop through results using zip to process each passage
- [x] For each passage: calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Build passage dict with rule_id, title, text, source from metadata, plus calculated score
- [x] Append passage dict to results list
- [x] Return the results list (already in best-first order from ChromaDB)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all IDs mentioned in reply
- [x] Build a set of valid IDs: extract rule_id from each dict in passages list
- [x] Create empty result list to preserve order
- [x] Loop through found IDs from reply (in first-mention order)
- [x] For each ID: if it's in valid set AND not already in result list, append it
- [x] Return the result list

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass except the live test (which should be skipped)
- [x] If any test fails, debug and fix before proceeding

## Step 5: Build the index
- [x] Execute `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

## Step 6: Test with live queries
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Verify only rules mentioned in reply appear in citations
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (it's made up)

## Step 7: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any issues found

## Step 8: Write test report
- [x] Document test results with actual command output quotes
- [x] Confirm all success criteria are met
- [x] Prepare for student review
