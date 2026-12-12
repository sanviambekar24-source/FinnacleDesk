# Requirements verification questions: Module 2

## Question 1: Rule text boundaries
When extracting rule text, should I include the heading line itself (e.g., "### FIN-001 Meals") in the rule's `text` field, or only the content that follows?

**Options:**
A. Include the heading in the `text` field  
B. Exclude the heading from the `text` field (recommended)  
C. Other (please describe)

**Recommendation:** B — The `full_content` field already combines `rule_id`, `title` and `text`, so the text should be just the body content.

[Answer]:
B
---

## Question 2: Whitespace handling
How should leading/trailing whitespace be handled in the extracted rule text?

**Options:**
A. Strip all leading and trailing whitespace (recommended)  
B. Preserve all whitespace exactly as in the markdown  
C. Strip blank lines but keep indentation  
D. Other (please describe)

**Recommendation:** A — Clean text makes better embeddings and is easier to read in citations.

[Answer]:
A
---

## Question 3: Empty or malformed rules
If the handbook has a heading that matches the pattern but no text before the next heading, should that be included as a rule with empty text?

**Options:**
A. Include it with empty text  
B. Skip it and don't add to the list (recommended)  
C. Raise an error  
D. Other (please describe)

**Recommendation:** B — An empty rule provides no information for search, though the test expects exactly 12 rules so the handbook shouldn't have empty ones.

[Answer]:
B
---

## Question 4: Score clamping
If Chroma returns a cosine distance outside [0, 1] (which shouldn't happen but could with floating-point errors), should the score be clamped?

**Options:**
A. Clamp to [0, 1] using max(0, min(1, score)) (recommended)  
B. Trust Chroma's value without clamping  
C. Raise an error if out of range  
D. Other (please describe)

**Recommendation:** A — Better safe than sorry with floating-point arithmetic, and the score must be 0 to 1.

[Answer]:
A
---

## Question 5: Search result ordering
The passages should be "best first" by score. If two passages have exactly the same score, what order should they be in?

**Options:**
A. Keep Chroma's order (recommended)  
B. Sort by rule_id alphabetically  
C. Order doesn't matter for equal scores  
D. Other (please describe)

**Recommendation:** A — Chroma may use tie-breaking logic internally, so preserving its order is simplest.

[Answer]:
A
---

## Question 6: Rule ID extraction in found_rule_ids
When scanning the reply for rule IDs, should I match them case-sensitively?

**Options:**
A. Case-sensitive match only (FIN-001, not fin-001) (recommended)  
B. Case-insensitive match  
C. Other (please describe)

**Recommendation:** A — The handbook uses uppercase rule IDs (FIN-001, AUTO-001), and the pattern `\b[A-Z]+-\d{3}\b` is case-sensitive.

[Answer]:
A
---

## Assumptions

1. The handbook always has exactly 12 rules matching the `RULE_ID_PATTERN`.
2. Rule IDs are unique in the handbook (no duplicate FIN-001).
3. The `RULE_ID_PATTERN` regex correctly identifies all rule headings and only rule headings.
4. Chroma's `query()` method returns results with a `distances` field containing cosine distances.
5. The reply from Gemini is plain text (not markdown with special formatting that could hide rule IDs).
6. Rule IDs in the reply appear as bare tokens (FIN-001), not embedded in URLs or file paths.
