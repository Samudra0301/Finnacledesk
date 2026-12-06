# Requirements Verification Questions: Module 3b

Before I write the requirements, I need your decisions on these design points. Each question has options A to D, plus "Other" if you have a different approach. I've marked my recommended option and explained why in one sentence.

---

## Question 1: Staff ID pattern matching

When the guard checks for staff IDs, should it match:

**A) Exactly the pattern E followed by digits (E012, e012), requiring at least 3 digits** ⭐ Recommended  
Matches the examples in the prompt and the test cases exactly, using a simple regex like `\b[Ee]\d{3,}\b`.

**B) Any occurrence of E followed by one or more digits (E1, e99)**  
Catches more patterns but might have false positives with words like "example" or "e3".

**C) Only uppercase E followed by digits (E012), case-sensitive**  
Simpler but misses lowercase variants that people might type.

**D) A fixed list of valid employee IDs from employees.csv**  
More precise but slower and requires reading the CSV every time.

**Other (please describe):**

[Answer]:

---

## Question 2: What if the message mentions multiple staff IDs?

If a message says "Compare E012 and E015", should the guard:

**A) Refuse if any ID in the message is not the asker's** ⭐ Recommended  
Conservative and safe; ensures the guard never lets through a request about another employee.

**B) Allow it if one of the IDs is the asker's own**  
Permits comparisons where the asker is included, but might leak another employee's data.

**C) Refuse only if all IDs are different from the asker's**  
More permissive but risks allowing questions about others if the asker includes themselves.

**D) Count how many IDs are mentioned and refuse only if more than one is not the asker's**  
Complex logic that may confuse the student learning the guardrail concept.

**Other (please describe):**

[Answer]:

---

## Question 3: LangGraph state structure

The agent needs to track the conversation, the steps, the token counts and the number of AI calls. Should the state be:

**A) A TypedDict with conversation (list of Content), steps (list of dicts), ai_calls (int), and token fields** ⭐ Recommended  
Type-safe with Python's typing, clear field names, and matches how the tests expect the returned data.

**B) A Pydantic model with validation**  
Adds validation overhead that this small agent doesn't need.

**C) A plain dict with string keys**  
Works but loses type hints and is harder to maintain.

**D) Separate state classes for each step (ModelState, ToolState)**  
Over-engineered for a simple two-node graph.

**Other (please describe):**

[Answer]:

---

## Question 4: When the agent hits the 4-call limit

If the model has made 4 AI calls and still wants to call a tool, should the agent:

**A) Stop immediately and return whatever text the model gave so far (empty string if it only requested tools)** ⭐ Recommended  
Enforces the guardrail strictly; the tests expect `ai_calls <= 4` and check that a looping model stops at 4.

**B) Make one final AI call asking the model to summarize without tools**  
Exceeds the 4-call limit to get a better answer, which violates the guardrail.

**C) Return a hardcoded message like "I couldn't complete this request"**  
Clearer to the user but masks what the model was trying to do.

**D) Allow the tool call but refuse to make another AI call after it**  
Still enforces 4 AI calls, but lets the agent do more work than the prompt allows.

**Other (please describe):**

[Answer]:

---

## Question 5: Order of steps in the returned list

The tests expect steps in the order they happened: AI call 1, tool call 1, AI call 2, etc. Should the agent:

**A) Append each step to the state's steps list as it happens, inside the node that runs it** ⭐ Recommended  
Gives the correct order automatically, and changing state inside nodes is what LangGraph expects.

**B) Store AI steps separately from tool steps, then merge them at the end**  
Risks getting the order wrong if the merge logic has a bug.

**C) Track timestamps and sort the steps before returning**  
Adds complexity for no benefit when appending in order is simpler.

**D) Let LangGraph's built-in tracing reconstruct the order**  
LangGraph doesn't expose the step order in a format the chat page can use.

**Other (please describe):**

[Answer]:

---

## Assumptions I'm making

1. **The asker's own ID is always valid:** If the message says "Show me E017's claims" and the asker is E017, the guard lets it through (the test `test_the_guard_lets_through_no_id_or_the_askers_own` confirms this).

2. **The 4-call limit counts only AI calls, not tool calls:** The constant is named `MAX_AI_CALLS` and the test checks `result["ai_calls"] <= 4`, so a turn with 4 AI calls and 3 tool calls is allowed.

3. **The agent always starts the conversation with the user's message:** The prompt says to start with `[types.Content(role="user", parts=[types.Part(text=text)])]`, and the model replies from there.

4. **Tool errors are returned as-is to the model:** `model_tools.py` has `tool_step()` that handles exceptions, and the test doesn't mock tool failures, so I assume the agent passes errors to the model in the tool reply and continues.

5. **The agent returns an empty reply if it hits the limit without an answer:** The prompt says "reply: the model's final text ("" if it stopped at the limit without one)", and the test `test_the_agent_stops_after_four_ai_calls` doesn't check the reply's content, so an empty string is acceptable.

Please fill in [Answer]: for each question.
