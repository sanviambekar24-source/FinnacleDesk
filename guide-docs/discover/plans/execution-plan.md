# Execution Plan: Module 3b - The Guard and the Agent

## Files to change (in order)

### 1. guard.py

**What:** Fill in `refusal_for(text, asker_id)` to refuse questions about other employees' claims.

**Changes:**
- Import `re` for regular expressions
- Define a regex pattern for staff IDs: `E` (case-insensitive) followed by exactly 3 digits
- Find all staff IDs in the message text
- If any ID is found that is not the asker's ID (case-insensitive comparison), return `{"title": "Access denied", "reason": "You can only ask about your own claims"}`
- Otherwise return `None`

**Why first:** The guard is simpler than the agent, and it has no dependencies on other code I'm writing. Testing it first confirms the pattern matching works.

---

### 2. agent.py

**What:** Fill in `answer(session, text, asker_id)` to build a LangGraph StateGraph that loops (model → tools → model) until the model answers or reaches 4 AI calls.

**Changes:**
- Import LangGraph components: `StateGraph`, `END`, `TypedDict`, `Annotated`, and the `add` reducer from `operator`
- Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Import `types.Content` and `types.Part` from `google.genai`
- Define the state schema as a `TypedDict` with:
  - `conversation`: list of Content objects
  - `steps`: list of step dicts
  - `ai_calls`: int
  - `input_tokens`, `output_tokens`, `total_tokens`: ints
  - `tool_results`: list of dicts with `{"name": str, "data": Any}`
  - `session`: the MCP ClientSession
  - `asker_id`: str
  - Use `Annotated[list, add]` for lists and `Annotated[int, add]` for token counts so they accumulate
- Define `model_step(state)` that:
  - Gets the tools with `await list_tools(state["session"])`
  - Calls `await call_model(state["conversation"], tools)`
  - Appends the result's content to `conversation`
  - Increments `ai_calls`
  - Adds the AI step to `steps`
  - Accumulates tokens
  - Returns the updates (LangGraph merges them into state)
- Define `tool_step(state)` that:
  - Gets the last message's tool calls from `state["conversation"][-1]`
  - For each tool call, calls `await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])` and catches exceptions
  - Times each tool call
  - Appends a tool step for each call
  - Appends a tool result dict for each call
  - Builds the tool reply message with `tool_reply(calls_and_results)` and appends it to `conversation`
  - Returns the updates
- Define `route_after_model(state)` that:
  - Checks if the last message has tool calls and `ai_calls < MAX_AI_CALLS`
  - Returns `"tools"` if yes, `END` if no
- Build the graph:
  - Create `StateGraph(State)`
  - Add nodes: `"model"` with `model_step`, `"tools"` with `tool_step`
  - Set `"model"` as the entry point
  - Add conditional edge from `"model"` using `route_after_model`
  - Add edge from `"tools"` back to `"model"`
  - Compile the graph
- Run the graph with initial state (user's message, session, asker_id)
- Extract the final state and return the dict with reply, steps, ai_calls, tokens, and tool_results

**Why second:** The agent depends on the guard being done conceptually (the guard runs first), but not in code. Building it after the guard means I can run both tests together.

---

## Tests to write

**No new test files.** The locked test file `tests/test_module3b.py` has all the tests needed. I will not change it.

---

## What I will not do

1. **Conversation memory:** The agent starts each message fresh. Memory (keeping earlier messages in the conversation) is in the full build only.

2. **Questions back to the user:** If the agent cannot answer, it returns an empty reply or what the model said. It does not ask the user for more information.

3. **YAML allow-list:** The guard uses a regex pattern. An allow-list of authorized staff IDs is in the full build only.

4. **Retry logic for AI calls:** If `call_model()` fails, the exception propagates. The given `call_model()` already has retry logic inside (tenacity decorator).

5. **Streaming responses:** The agent returns the complete reply after all steps finish. Streaming is not in this module.

6. **Custom tool schemas:** The agent uses the tools the MCP server provides with `list_tools()`. It does not define its own tools.

