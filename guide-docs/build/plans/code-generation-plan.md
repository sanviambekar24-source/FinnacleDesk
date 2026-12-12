# Code Generation Plan: Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- [x] Convert matches to a list to allow indexing
- [x] Loop through matches with enumeration to get current and next positions
- [x] For each match, extract rule_id from group(1) and title from group(2)
- [x] Calculate text start position: match.end() (after the heading line)
- [x] Calculate text end position: next match's start() if exists, else len(text)
- [x] Extract and strip the text between start and end positions
- [x] Skip rules with empty text after stripping
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call embed_question(question) to get the question vector
- [x] Call open_collection() to get the Chroma collection
- [x] Call collection.query(query_embeddings=[question_vector], n_results=TOP_K)
- [x] Extract ids, distances, and metadatas from the result dict
- [x] Handle the nested list structure (Chroma returns [[ids]], [[distances]], [[metadatas]])
- [x] Loop through results using zip(ids[0], distances[0], metadatas[0])
- [x] For each result, calculate score = 1 - distance
- [x] Clamp score to [0, 1] using max(0, min(1, score))
- [x] Build passage dict with rule_id, title, text, source from metadata, and score
- [x] Append passage dict to results list
- [x] Return the list (already in Chroma's best-first order)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use RULE_ID.findall(reply) to extract all rule IDs from the reply text
- [x] Build a set of rule_ids from the passages list using set comprehension
- [x] Filter the found IDs, keeping only those present in the passages set
- [x] Remove duplicates while preserving order using dict.fromkeys()
- [x] Convert back to list and return

## Step 4: Run all tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all tests pass
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation for FIN-099
- [x] Run `uv run check.py` and verify all checks pass
- [x] Write test report with quoted output from all five commands
