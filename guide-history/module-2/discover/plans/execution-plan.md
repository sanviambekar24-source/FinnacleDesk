# Execution Plan: Module 2

## Files to change

### 1. `build_index.py` — Fill `split_into_rules()`
**What:** Parse the cleaned handbook text and extract each rule as a dict with rule_id, title, text, and full_content.  
**Why:** The index builder needs one passage per rule to embed and store in Chroma.  
**How:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings and their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from the end of the heading to the start of the next heading (or end of file)
- Strip whitespace from the text
- Skip any rule with empty text (though the handbook shouldn't have any)
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return the list of rule dicts in handbook order

### 2. `handbook_search.py` — Fill `search()`
**What:** Return the TOP_K closest handbook passages to the question, best first, each with metadata and a score.  
**Why:** The handler needs relevant passages to give Gemini as context.  
**How:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- Extract ids, distances, and metadatas from the query result
- For each result, build a dict with rule_id, title, text, source (from metadata) and score = max(0, min(1, 1 - distance))
- Return the list in Chroma's order (already best-first)

### 3. `handbook_search.py` — Fill `found_rule_ids()`
**What:** Return the rule IDs the reply mentions that the search actually found, in the order the reply first mentions them.  
**Why:** Citations must only show sources the search found, never hallucinated IDs.  
**How:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply
- Build a set of rule IDs from the passages list for fast lookup
- Filter the reply's IDs, keeping only those in the passages set
- Remove duplicates while preserving order (using a seen set or dict.fromkeys())
- Return the filtered list

## Tests to run

1. `uv run pytest tests/test_module2.py` — All unit tests must pass (live test skipped without RUN_LIVE=1)
2. `uv run build_index.py` — Must end with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` — Must cite FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` — Must show no citation for FIN-099
5. `uv run check.py` — All linters and type checkers must pass

## What we will NOT do

- Change the download logic, embedding calls, or Chroma storage in `build_index.py`
- Change `open_collection()` or `embed_question()` in `handbook_search.py`
- Modify `handler.py`, `main.py`, `ui/`, or the locked test file `tests/test_module2.py`
- Add new dependencies or change `chromadb` from version 1.5.9
- Create extra test files (optional, suggested at end if useful)
- Build anything beyond the three functions specified in the task
