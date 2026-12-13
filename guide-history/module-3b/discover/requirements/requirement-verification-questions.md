# Requirements Verification Questions: Module 3b

## Question 1: Staff ID pattern matching

When checking if a message names another employee's ID, should the guard:

A. Match only the exact pattern `E` followed by 3 digits (E012, e012), case-insensitive  
B. Match `E` followed by any number of digits (E12, E0123, e1)  
C. Match the pattern anywhere in the text, even inside words (like "WE012" or "E012A")  
D. Other (please describe)

**Recommended: A** — The context shows staff IDs as E012, and tests use E012, E013, E017. Three digits is the standard format.

[Answer]: A

---

## Question 2: What counts as "another employee's ID"

If a message contains multiple staff IDs (for example "Compare E012 and E017"), and one of them is the asker's own ID, should the guard:

A. Refuse it (any mention of another employee's ID triggers refusal)  
B. Allow it (the asker's own ID is present, so it's about them)  
C. Refuse only if the asker's ID is not mentioned at all  
D. Other (please describe)

**Recommended: A** — The guardrail is "a question about another employee's claims is refused", and "Show me E012's claims" from E017 should be refused. The simplest rule is: if the message names any staff ID that isn't the asker's, refuse it.

[Answer]: A

---

## Question 3: Refusal message wording

For the refusal title and reason, should they:

A. Be technical: title "Unauthorized access", reason "You may only view your own expense claims"  
B. Be plain and brief: title "Access denied", reason "You can only ask about your own claims"  
C. Explain the rule: title "Privacy protection", reason "For privacy, employees can only view their own expense data"  
D. Other (please describe)

**Recommended: C** — The student is learning guardrails, and explaining why the rule exists (privacy) teaches the purpose. The wording is still plain English.

[Answer]: B

---

## Question 4: Agent loop termination

When the agent reaches MAX_AI_CALLS (4 calls), should it:

A. Return an empty reply ("") with the steps it did make  
B. Return a generic message like "I need more information to answer that"  
C. Return the last thing the model said, even if it was asking for another tool  
D. Other (please describe)

**Recommended: A** — The tests expect `reply` to be `""` when stopped at the limit, and `handler.py` already has a fallback: it replaces an empty reply with "I couldn't answer that here. Please contact the Finance team."

[Answer]: A - Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'.

---

## Question 5: LangGraph routing logic

After the model step, the edge should send the work to the tool step if:

A. The model asked for tools AND ai_calls < MAX_AI_CALLS  
B. The model asked for tools (ignore the limit; the model step will handle it)  
C. The model asked for tools AND ai_calls <= MAX_AI_CALLS  
D. Other (please describe)

**Recommended: A** — The model step increments `ai_calls`. After the 4th call, if the model asks for more tools, the edge should end instead, so the loop stops at exactly 4 AI calls.

[Answer]: A

---

## Question 6: Tool call error handling

If a tool call fails (raises an exception), should the agent:

A. Stop immediately and return what it has so far  
B. Pass the error back to the model as a function response, and let the model decide what to do next  
C. Retry the tool call once before passing the error to the model  
D. Other (please describe)

**Recommended: B** — The helpers already support this: `tool_step()` formats errors, and `tool_reply()` accepts `(tool_call, Exception)` tuples. The model can then apologize or try a different tool.

[Answer]: D - Tell the model. The given tool_reply() and tool_step() already handle a failed tool.

---

## Assumptions

1. The guard runs synchronously (no async needed), because it only checks text with a regex.
2. The agent state will track: the conversation (list of Content objects), steps taken, ai_calls count, and totals for tokens.
3. Tool results are accumulated in state so they can be returned in the final dict.
4. LangGraph's `StateGraph` will use `TypedDict` for the state schema, with `Annotated` fields that use the `add` reducer for lists and totals.
5. The agent's initial state includes the user's message as the first Content in the conversation.

