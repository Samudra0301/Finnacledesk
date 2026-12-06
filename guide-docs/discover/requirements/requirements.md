# Requirements: Module 3b - Guard and Agent

## Goal

Build two functions that together create a safe AI agent for FinnacleDesk: a guard that blocks requests about other employees before any AI call, and an agent that uses LangGraph to let the AI model choose which tools to call, with a hard limit on how many AI calls one message can make.

## Functional Requirements

### FR1: Guard blocks questions about other employees
The `guard.refusal_for(text, asker_id)` function scans the message text for staff IDs (pattern: E followed by 3 or more digits, case-insensitive). If the message contains any staff ID that is not the asker's own ID, the function returns a dict with `title` and `reason` keys, both in plain English. If the message contains no staff ID, or only the asker's own ID, the function returns None and the message continues to the agent.

**Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims", "show me e012's claims" and "What did E013 claim?" all return a refusal when the asker is E017. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is the status of my last claim?" and messages mentioning E017 when the asker is E017 return None.

### FR2: Refused messages make no AI call and no tool call
When `handler.handle()` receives a refusal from the guard, it must not call the agent at all. The response steps list contains only one step with `kind: "refusal"`.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017, and verifies the fake model's call count is 0 and the steps list is `["refusal"]`.

### FR3: Agent runs a model-tool loop with LangGraph
The `agent.answer(session, text, asker_id)` function builds a LangGraph `StateGraph` with two nodes (a model step and a tool step) and a conditional edge that routes from the model to the tool when the model requests tools, from the tool back to the model, and from the model to END when the model gives an answer or when 4 AI calls have been made. State changes (appending to the conversation, incrementing counters, adding steps) happen only inside the nodes, not in the edge.

**Test:** `test_the_agent_calls_the_tool_then_answers` uses a fake model that requests `get_my_expense_claims` once, then answers "Your last claim, EXP-0033, is pending." The test checks that the reply is correct, `ai_calls` is 2, and the tool ran.

### FR4: Agent stops after 4 AI calls
The agent tracks how many times it has called the AI model. When the count reaches `MAX_AI_CALLS` (4), the conditional edge sends the graph to END, even if the model just requested tools. The returned `reply` is whatever text the model gave in its last turn (an empty string if that turn only requested tools).

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that always requests tools (never gives an answer). The test checks the model was called at most 4 times and `result["ai_calls"] <= 4`.

### FR5: Steps are returned in the order they happened
The agent appends to the state's `steps` list each time a node runs. The model step appends an AI step (made with `ai_step(number, result)`), and the tool step appends one tool step per tool called (made with `tool_step(name, result, seconds)`). The final returned dict contains the steps list in this order.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks the kinds list is `["ai", "tool", "ai"]` for a one-tool-call turn.

### FR6: Token counts are summed across all AI calls
Each AI call returns `usage_metadata` with `input_tokens`, `output_tokens` and `total_tokens`. The agent sums these across all calls and returns the totals in the final dict.

**Test:** `test_the_tokens_are_added_up` checks that two AI calls, each with 100 input and 20 output tokens, return totals of (200, 40, 240).

## Guardrails (enforced in code)

### G1: No data about other employees reaches the AI model
The guard runs before `agent.answer()` is called (this is already in `handler.py`). If the guard returns a refusal, `handler.handle()` returns immediately and never calls `run_with_mcp()`. This means a request like "Show me E012's claims" when the asker is E017 is blocked in pure Python code, with no prompt or AI call involved, so the model cannot be talked out of the rule.

**How it's enforced:** `handler.py` already has `refusal = guard.refusal_for(text, asker_id); if refusal: return _refusal(...)` before the `run_with_mcp()` call. The guard's regex check is code, not a prompt instruction.

### G2: One message cannot make more than 4 AI calls
The agent's conditional edge checks `state["ai_calls"] >= MAX_AI_CALLS` after every model step. If true, the edge returns `END` and the graph stops. This is a hard limit in the graph's control flow, not a prompt instruction, so a confused or adversarial model cannot bypass it.

**How it's enforced:** The edge function (usually a lambda or a small function passed to `add_conditional_edges`) returns the string `END` when the limit is reached, and LangGraph's execution engine stops the graph. The count is incremented in the model node, which runs before the edge.

## How Requirements Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1 | Run the guard with messages containing E012, e012, E013 as E017; also with no ID and E017's own ID | Refuses other IDs, returns None for no ID or own ID |
| FR2 | Send a refused message through `handler.handle()` with a fake model | Model call count is 0, steps list is `["refusal"]` |
| FR3 | Run the agent with a fake model that requests a tool once | Reply is correct, ai_calls is 2, tool result is in tool_results |
| FR4 | Run the agent with a fake model that always requests tools | Model call count ≤ 4, ai_calls ≤ 4 |
| FR5 | Run the agent with a one-tool-call turn | Step kinds are `["ai", "tool", "ai"]` |
| FR6 | Run the agent with a fake model that returns fixed token counts | Totals are (200, 40, 240) for two calls |
| G1 | Check handler.py's control flow | The guard runs before run_with_mcp(); a refusal returns early |
| G2 | Read agent.py's edge function | The edge checks ai_calls >= MAX_AI_CALLS and returns END |

All six functional requirements and two guardrails are covered by the locked tests in `tests/test_module3b.py`, plus the success criteria commands that run the desk end-to-end (asking about meal limits, claims and refused requests).
