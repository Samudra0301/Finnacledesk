# Code Generation Plan: Module 3b

## Step 1: Implement the guard function in `guard.py`
- [x] Import the `re` module at the top of the file
- [x] Write the regex pattern `\b[Ee]\d{3,}\b` to match staff IDs (E or e, followed by 3+ digits)
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Compare each found ID to the asker's ID (case-insensitive with `.upper()`)
- [x] If any ID is different, return `{"title": "...", "reason": "..."}` with clear English
- [x] If no other IDs found, return None
- [x] Test: Run `pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` and `test_the_guard_lets_through_no_id_or_the_askers_own`

## Step 2: Define the state structure in `agent.py`
- [x] Import `TypedDict` from `typing`, plus `Any`, `Awaitable`
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `types` from `google.genai` for `Content` and `Part`
- [x] Import `time` to measure tool call duration
- [x] Define `AgentState` as a `TypedDict` with:
  - `conversation`: list (of Content objects)
  - `steps`: list (of step dicts)
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list (of dicts with "name" and "data")

## Step 3: Write the model step function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Get the tools with `await list_tools(session)` (session will be in closure)
- [x] Call `await call_model(state["conversation"], tools)` and save the result
- [x] Increment `state["ai_calls"]` by 1
- [x] Add the result's tokens to `state["input_tokens"]`, `state["output_tokens"]`, `state["total_tokens"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Return the modified state

## Step 4: Write the tool step function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the last message in `state["conversation"]` (it's the model's reply with tool calls)
- [x] Extract `tool_calls` from that message's parts (look for `part.function_call`)
- [x] For each tool call:
  - [x] Record the start time with `time.time()`
  - [x] Call `await call_tool(session, call.name, dict(call.args), asker_id)` in a try/except
  - [x] Calculate elapsed seconds
  - [x] Append `tool_step(call.name, result_or_exception, seconds)` to `state["steps"]`
  - [x] Append `{"name": call.name, "data": result_or_exception}` to `state["tool_results"]`
  - [x] Collect `(call, result_or_exception)` tuples for the reply
- [x] Create the tool reply message with `tool_reply(calls_and_results)`
- [x] Append it to `state["conversation"]`
- [x] Return the modified state

## Step 5: Write the routing edge function
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] Get the last message in `state["conversation"]`
- [x] Check if it has any tool calls (parts with `function_call`)
- [x] If it has tool calls, return `"tool_step"` (the name of the tool node)
- [x] Otherwise return `END`

## Step 6: Build and run the graph in `answer()`
- [x] Replace the `NotImplementedError` with the graph construction
- [x] Get the `session` and `asker_id` from the function's parameters
- [x] Create closures for `model_step` and `tool_step` that have `session` and `asker_id` in scope
- [x] Create the initial state: conversation with the user's message, all counters at 0
- [x] Create `StateGraph(AgentState)`
- [x] Add the model node: `graph.add_node("model_step", model_step_closure)`
- [x] Add the tool node: `graph.add_node("tool_step", tool_step_closure)`
- [x] Add the starting edge: `graph.add_edge(START, "model_step")`
- [x] Add the conditional edge: `graph.add_conditional_edges("model_step", route_after_model)`
- [x] Add the tool-to-model edge: `graph.add_edge("tool_step", "model_step")`
- [x] Compile the graph: `app = graph.compile()`
- [x] Run the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Extract the reply: get the text from the last model message in the conversation (empty string if none)
- [x] Return a dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Step 7: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py -v` and check all tests pass
- [x] If any test fails, read the error, fix the issue, and run again

## Step 8: Run the success criteria commands
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI call or tool call in steps
- [x] Run `uv run check.py` and verify every line passes

## Notes
- The session and asker_id need to be available inside the model and tool steps, so I'll use closures (inner functions that capture those variables) or pass them through the state dict.
- LangGraph's `add_conditional_edges` takes the routing function and calls it with the state after the source node runs. The function returns a string that matches a node name or END.
- State changes inside the edge are ignored by LangGraph, so all appending to lists and incrementing counters must happen in the step functions (nodes).
