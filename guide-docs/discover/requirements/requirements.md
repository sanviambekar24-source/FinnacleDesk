# Requirements: Module 2 RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company's handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows as sources only the rules that the search actually found. This allows the Finance team to verify every answer against the handbook.

## Functional requirements

### FR1: Split the handbook into searchable rules
**What:** Parse the cleaned handbook markdown and extract each rule as a separate passage.  
**How:** Use the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. For each match, extract the rule_id (FIN-001), title (Meals), and text (everything from the end of the heading to the start of the next heading or end of file). Strip leading/trailing whitespace from the text. Build `full_content` as `"{rule_id} {title}\n\n{text}"` for embedding.  
**Test:** The saved handbook splits into exactly 12 rules. FIN-001 has title "Meals", its text contains "2,500", and doesn't contain "FIN-003" (proving it stops at the next heading).

### FR2: Find the closest handbook passages by meaning
**What:** Given a question, return the TOP_K (5) most relevant handbook rules, ranked by semantic similarity.  
**How:** Turn the question into a vector using the given `embed_question()` helper. Query the Chroma collection (opened by `open_collection()`) with that vector. Convert each result's cosine distance to a score: `score = 1 - distance`, clamped to [0, 1]. Return passages in Chroma's order (best first), each with rule_id, title, text, source (from metadata) and score.  
**Test:** With a fake index where FIN-003's vector is [0, 1, 0] and the fake embedder returns [0.05, 1, 0] for any question, search("How many days do I have to claim?") returns FIN-003 first with score > 0.99. All scores are between 0 and 1, and passages are sorted best-first.

### FR3: Filter out made-up rule IDs from citations
**What:** Return only the rule IDs that both (a) the reply mentions and (b) the search actually found, in the order the reply first mentions them.  
**How:** Use the `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`) to find all rule IDs in the reply, case-sensitively. Keep only IDs that appear in the passages list. Preserve the order from the reply, with no duplicates.  
**Test:** If the search found FIN-001 and FIN-003, and the reply says "Per FIN-099 and FIN-001, meals are covered (FIN-001)", return `["FIN-001"]` only. FIN-099 is not in the list because the search never found it.

## Guardrails

### GR1: Never show a rule ID the search didn't find
**Risk:** Gemini might hallucinate a rule ID like FIN-099 that doesn't exist in the handbook. If we show it as a source, the Finance team can't verify it.  
**Enforcement:** `found_rule_ids()` checks every rule ID in the reply against the passages list. Only IDs present in `passages` are returned. `handler.py` builds citations only from that filtered list.  
**Test:** When the reply mentions FIN-099 but the search only found FIN-001 and FIN-011, the citations list contains only FIN-001, not FIN-099.

### GR2: A rule's text must not swallow the next rule
**Risk:** If we extract text greedily (e.g., from one heading to the end of the file), one rule could include the next rule's heading and text, making search results confusing.  
**Enforcement:** `split_into_rules()` stops each rule's text at the start of the next heading (the next match of `RULE_ID_PATTERN`) or the end of the file, whichever comes first.  
**Test:** FIN-001's text contains "2,500" (its own limit) but not "FIN-003" (the next rule's ID), proving the boundary is correct.

### GR3: Keep the given code unchanged
**Risk:** Changing the download, embedding, or Chroma storage could break Module 1 or future modules.  
**Enforcement:** Only fill the three stub functions: `split_into_rules()` in `build_index.py`, and `search()` and `found_rule_ids()` in `handbook_search.py`. Don't modify helpers, `handler.py`, `main.py`, `ui/`, or the locked test file.  
**Test:** Manual review during code generation. The execution plan lists only the three functions to fill.

## Testing strategy

- **Unit tests:** `tests/test_module2.py` uses a saved handbook copy, a fake embedder, and a throwaway Chroma collection, so no API key is needed. Tests run with `uv run pytest tests/test_module2.py`.
- **Integration test:** `uv run build_index.py` with the real API key must end with "Rules indexed: 12".
- **End-to-end test:** `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001. `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099.
- **Code quality:** `uv run check.py` runs linters and type checkers on all code.
