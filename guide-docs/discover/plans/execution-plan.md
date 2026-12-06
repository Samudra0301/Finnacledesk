# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in the `refusal_for(text, asker_id)` function.

**How:** Use a regex pattern `\b[Ee]\d{3,}\b` to find all staff IDs in the message text. Extract the asker's ID from `asker_id`. If any matched ID is different from the asker's (case-insensitive comparison), return a dict with `title` and `reason`. Otherwise return None.

**Why this order:** The guard must work before the agent, and it's simpler: one function with no dependencies beyond Python's `re` module.

### 2. `agent.py`
**What:** Fill in the `answer(session, text, asker_id)` function.

**How:** 
- Define a TypedDict for the graph's state with fields: `conversation` (list of Content), `steps` (list of dicts), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results` (list of dicts).
- Create a `StateGraph` with two nodes: `model_step` (calls `call_model()`, appends the AI step, increments `ai_calls`, updates tokens, appends the model's Content to conversation) and `tool_step` (calls `call_tool()` for each requested tool, appends tool steps, appends the tool reply Content to conversation).
- Add a conditional edge from `model_step` that routes to END if `ai_calls >= MAX_AI_CALLS` or if the model gave text (no tool calls), else routes to `tool_step`.
- Add an edge from `tool_step` back to `model_step`.
- Compile the graph, run it with initial state (conversation starting with the user's message, all counters at 0), and return the final state's data as a dict with the keys the tests expect.

**Why this order:** The agent needs the guard to work first (for handler.py to call both in order), and the agent is more complex: it has two nodes, state management, and a conditional edge.

## Tests to Write

No new tests. The locked tests in `tests/test_module3b.py` cover all requirements:
- Guard behavior (refuses other IDs, allows own ID or no ID)
- Refused messages make no AI call
- Agent's model-tool loop
- 4-call limit enforcement
- Steps in order
- Token counting
- Two messages through the chat page route

If I want to add extra tests (for example, a message with two different employee IDs, or the agent with zero tool calls), I'll put them in a new file like `tests/test_module3b_extra.py`.

## What I Will Not Do

- **Conversation memory:** Not in this module. The agent starts fresh with each message.
- **Questions back to the user:** The agent does not ask clarifying questions; it answers from the tools or says it couldn't answer.
- **YAML allow-list:** Not in this module. Every staff ID except the asker's is refused; there's no config for exceptions.
- **Changing the given files:** `mcp_runtime.py`, `model_tools.py`, `handler.py`, and `tests/test_module3b.py` stay as they are.
- **New dependencies:** `langgraph` 1.2.16 is already pinned in `pyproject.toml`.

## Summary

Two files change: `guard.py` gets a regex check, and `agent.py` gets a small LangGraph with two nodes and one conditional edge. The guard enforces "no other employee's data reaches the model" in code before the agent runs. The agent enforces "at most 4 AI calls per message" in its routing logic. Both guardrails are code, not prompts, so they cannot be bypassed.
