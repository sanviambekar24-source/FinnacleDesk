# Code Generation Plan: Module 3b

## Step 1: Fill in guard.refusal_for()
- [x] Import `re` at the top of `guard.py`
- [x] Define a regex pattern for staff IDs: `r'\b[eE]\d{3}\b'` (word boundary, E or e, exactly 3 digits, word boundary)
- [x] Use `re.findall(pattern, text)` to find all staff IDs in the message
- [x] Normalize the asker_id to uppercase for comparison
- [x] Loop through found IDs: if any ID (uppercased) is not equal to the asker's ID, return `{"title": "Access denied", "reason": "You can only ask about your own claims"}`
- [x] If no other employee's ID is found, return `None`
- [x] Remove the `raise NotImplementedError` line

## Step 2: Import dependencies in agent.py
- [x] Import from `operator`: `add`
- [x] Import from `typing`: `TypedDict`, `Annotated`, `Any`
- [x] Import from `langgraph.graph`: `StateGraph`, `END`
- [x] Import from `google.genai`: `types`
- [x] Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `time` for timing tool calls

## Step 3: Define the state schema
- [x] Create a `TypedDict` class named `State` with these fields:
  - `conversation`: `Annotated[list[types.Content], add]`
  - `steps`: `Annotated[list[dict], add]`
  - `ai_calls`: `Annotated[int, add]`
  - `input_tokens`: `Annotated[int, add]`
  - `output_tokens`: `Annotated[int, add]`
  - `total_tokens`: `Annotated[int, add]`
  - `tool_results`: `Annotated[list[dict], add]`
  - `session`: `Any` (the MCP ClientSession, passed through without reduction)
  - `asker_id`: `str` (passed through without reduction)

## Step 4: Implement model_step()
- [x] Define `async def model_step(state: State) -> dict`
- [x] Get the tools: `tools = await list_tools(state["session"])`
- [x] Call the model: `result = await call_model(state["conversation"], tools)`
- [x] Create the update dict with:
  - `conversation`: a list containing `result["content"]` (LangGraph will add it to the existing list)
  - `steps`: a list containing `ai_step(state["ai_calls"] + 1, result)`
  - `ai_calls`: 1 (adds to the existing count)
  - `input_tokens`: `result["usage_metadata"]["input_tokens"]`
  - `output_tokens`: `result["usage_metadata"]["output_tokens"]`
  - `total_tokens`: `result["usage_metadata"]["total_tokens"]`
- [x] Return the update dict

## Step 5: Implement tool_step()
- [x] Define `async def tool_step(state: State) -> dict`
- [x] Get the last message: `last_message = state["conversation"][-1]`
- [x] Get the tool calls: `tool_calls = [p.function_call for p in last_message.parts if p.function_call]`
- [x] Initialize empty lists for `calls_and_results`, `steps_to_add`, and `tool_results_to_add`
- [x] For each tool call:
  - Record the start time with `time.time()`
  - Try to call the tool: `result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - Catch any exception as `result`
  - Calculate `seconds = time.time() - start`
  - Append `(call, result)` to `calls_and_results`
  - Append `tool_step(call.name, result, seconds)` to `steps_to_add`
  - Append `{"name": call.name, "data": result}` to `tool_results_to_add`
- [x] Create the tool reply message: `reply_message = tool_reply(calls_and_results)`
- [x] Return the update dict with:
  - `conversation`: a list containing `reply_message`
  - `steps`: `steps_to_add`
  - `tool_results`: `tool_results_to_add`

## Step 6: Implement route_after_model()
- [x] Define `def route_after_model(state: State) -> str`
- [x] Get the last message: `last_message = state["conversation"][-1]`
- [x] Check if it has tool calls: `has_tool_calls = any(p.function_call for p in last_message.parts if p.function_call)`
- [x] If `has_tool_calls and state["ai_calls"] < MAX_AI_CALLS`, return `"tools"`
- [x] Otherwise return `END`

## Step 7: Build and compile the graph
- [x] Create the graph: `graph = StateGraph(State)`
- [x] Add the model node: `graph.add_node("model", model_step)`
- [x] Add the tool node: `graph.add_node("tools", tool_step)`
- [x] Set the entry point: `graph.set_entry_point("model")`
- [x] Add the conditional edge: `graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})`
- [x] Add the edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

## Step 8: Implement answer() to run the graph
- [x] In the `answer()` function body, create the initial state dict with:
  - `conversation`: a list containing one `types.Content(role="user", parts=[types.Part(text=text)])`
  - `steps`: empty list
  - `ai_calls`: 0
  - `input_tokens`, `output_tokens`, `total_tokens`: 0
  - `tool_results`: empty list
  - `session`: the session parameter
  - `asker_id`: the asker_id parameter
- [x] Run the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Extract the reply: get the last message's text if it's from the model and has no tool calls, otherwise `""`
- [x] Return a dict with:
  - `reply`: the extracted reply text
  - `steps`: `final_state["steps"]`
  - `ai_calls`: `final_state["ai_calls"]`
  - `input_tokens`: `final_state["input_tokens"]`
  - `output_tokens`: `final_state["output_tokens"]`
  - `total_tokens`: `final_state["total_tokens"]`
  - `tool_results`: `final_state["tool_results"]`
- [x] Remove the `raise NotImplementedError` line

