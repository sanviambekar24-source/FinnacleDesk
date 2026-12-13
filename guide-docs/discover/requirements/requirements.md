# Requirements: Module 3b - The Guard and the Agent

## Goal

Add two guardrails to FinnacleDesk: refuse questions about other employees' claims before any AI call, and stop the agent loop after 4 AI calls so a confused model cannot spend money endlessly.

## Functional Requirements

### FR1: The guard refuses questions about other employees

**What:** If a message names a staff ID other than the asker's (for example E012 or e012), `guard.refusal_for(text, asker_id)` returns `{"title": "...", "reason": "..."}`. Otherwise it returns `None`.

**Details:**
- Staff IDs match the pattern: letter E (case-insensitive) followed by exactly 3 digits
- If the message names any staff ID that is not the asker's, refuse it
- The refusal title is "Access denied" and the reason is "You can only ask about your own claims"
- The guard runs synchronously (no async) and uses a regular expression

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason. `guard.refusal_for("Show me E017's claims", "E017")` returns `None`.

---

### FR2: The agent calls tools in a loop until it answers

**What:** `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with a model step and a tool step. The model decides which tools to call; the desk calls them; the model answers from what the tools returned.

**Details:**
- The model step calls `call_model(conversation, tools)` and appends the result to the conversation
- If the model asks for tools, the edge routes to the tool step (unless the limit is reached)
- The tool step calls each requested tool with `call_tool(session, name, arguments, asker_id)`, then appends the tool results to the conversation with `tool_reply()`
- After the tool step, the edge always routes back to the model step
- The agent returns a dict with: `reply` (the model's final text), `steps` (in the order they happened), `ai_calls`, token counts, and `tool_results`

**Test:** A message that asks for a handbook rule calls the model, then `search_handbook`, then the model again. The steps are `["ai", "tool", "ai"]`.

---

### FR3: The agent stops after 4 AI calls

**What:** The agent stops after at most `MAX_AI_CALLS = 4` calls to the AI model for one message.

**Details:**
- The model step increments `ai_calls` in state
- After the 4th AI call, if the model asks for more tools, the edge ends the loop instead of routing to the tool step
- When stopped at the limit without a reply, the agent returns `reply = ""`
- `handler.py` already replaces an empty reply with "I couldn't answer that here. Please contact the Finance team."

**Test:** A model that never stops asking for tools is called at most 4 times. The agent returns `ai_calls = 4`.

---

### FR4: Tool errors are passed back to the model

**What:** If a tool call raises an exception, the error is passed to the model as a function response, and the model continues (it can apologize or try a different tool).

**Details:**
- `call_tool()` can raise an exception
- The tool step catches it, formats it with `tool_step(name, exception, seconds)`, and includes `(tool_call, exception)` in the tuple for `tool_reply()`
- The model receives the error and decides what to say

**Test:** A tool that fails produces a step with `kind = "tool"` and a detail mentioning the error. The model's next response mentions the failure.

---

## Guardrails

### G1: No AI call for another employee's ID (enforced in code)

**What must never happen:** A question about another employee's claims reaches the AI model.

**How code enforces it:** `handler.py` calls `guard.refusal_for()` before `agent.answer()`. A refused message returns immediately, with no AI call and no tool call. The test checks that a fake model's `.calls` counter stays at 0 for a refused message.

---

### G2: Agent stops after 4 AI calls (enforced in code)

**What must never happen:** A confused model loops endlessly and spends money.

**How code enforces it:** The model step increments `ai_calls`. The routing edge checks `ai_calls < MAX_AI_CALLS` before sending work to the tool step. After the 4th call, the loop ends.

---

## How Requirements Will Be Tested

1. **Guard tests:** `pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` checks that E012 and e012 from E017 are refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that the asker's own ID is allowed.

2. **Guard integration:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` runs a refused message through `handler.handle()` and checks the fake model was never called, and the steps list has only `["refusal"]`.

3. **Agent loop:** `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for the claims tool once, then answers. Checks the reply is correct, `ai_calls = 2`, and the tool returned EXP-0033.

4. **Step order:** `test_the_steps_are_in_the_order_they_happened` checks the steps are `["ai", "tool", "ai"]`.

5. **Token totals:** `test_the_tokens_are_added_up` checks that token counts from two AI calls are summed.

6. **4-call limit:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that never stops asking for tools, and checks it is called at most 4 times.

7. **Chat route:** `test_two_messages_in_a_row_through_the_chat_page` sends two messages through the FastAPI route (`POST /api/chat`), checking each gets its own MCP connection and both succeed.

8. **Manual checks:** `uv run ask.py` with three different messages to verify the guard refuses E012 from E017, and the agent cites FIN-001 for a handbook question and EXP-0033 for a claims question.

9. **Code quality:** `uv run check.py` checks imports, type hints and line length.

