# Requirements - Module 3a: The claims tool

## Goal

Add an MCP tool that lets employees check their own expense claims through the AI assistant. This is the first tool that accesses private employee data, so the top requirement is security: an employee must never see someone else's claims, regardless of how the AI model phrases the question.

## Functional Requirements

### FR1: Return only the asker's claims
**What:** The tool returns all expense claims for the employee who is asking, sorted by expense date newest first.

**Why:** An employee needs to check their claim status ("Where is my meal claim from last week?"). Sorting newest-first matches how people think about recent expenses.

**How it works:** 
- Read the asker's employee_id from `ctx.request_context.meta.asker_id` using `getattr()` (the meta is an object, not a dict)
- Load `data/expense_claims.csv` and filter to rows where `employee_id` matches the asker
- Sort by `expense_date` descending (newest first)
- Return as JSON with all fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on

**Tested by:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_claims_come_newest_first` verifies E012's claims are ["EXP-0031", "EXP-0027"] in that order (Dec 2 before Nov 20).

---

### FR2: Accept no inputs from the AI model
**What:** The tool's input schema has zero fields. The AI model cannot pass any arguments.

**Why:** This is the security boundary. If the model could pass an `employee_id` argument, a malicious or confused prompt could ask for someone else's claims. By accepting no inputs, the tool gives the model no control over whose data is returned.

**How it works:** 
- Define an empty Pydantic model (inherits from `BaseModel` with no fields) to validate the input
- The tool function accepts only `ctx: Context`, no other parameters
- The tool's description explicitly states "Takes no input"

**Tested by:** `test_the_tool_takes_no_inputs` checks that `tool.inputSchema` has no properties.

---

### FR3: Include all claim fields in standard formats
**What:** Each claim in the response includes these fields:
- claim_id (string, e.g., "EXP-0033")
- employee_id (string, e.g., "E017")
- expense_date (string, YYYY-MM-DD format)
- vendor (string)
- category (string, e.g., "meal", "local_conveyance", "client_entertainment")
- amount (number, in rupees)
- status (string, e.g., "approved", "pending")
- decided_by (string or empty if pending)
- submitted_on (string, YYYY-MM-DD format)

**Why:** The AI needs complete information to answer questions like "What's the total of my approved claims?" or "Which claims are still pending?"

**How it works:** Read the CSV, convert each row to a dict with these exact field names. Keep dates as YYYY-MM-DD strings, amounts as numbers.

**Tested by:** `test_each_claim_has_the_described_fields` checks all 8 fields are present and `expense_date` is in correct format.

---

## Guardrails

**G1: Identity comes from the system, never the model**  
**What must never happen:** The tool must never use an employee_id from the AI model's arguments or context. Only the system-provided `asker_id` from `_meta` determines whose claims are returned.

**How code enforces it:** 
- The tool accepts no inputs (FR2), so the model has no way to pass an employee_id
- The asker is read from `ctx.request_context.meta.asker_id`, which the desk sets (see `mcp_runtime.py`), never from tool arguments
- If `_meta` has no `asker_id`, the tool raises an error instead of defaulting or guessing

**Verified by:** `test_an_employee_sees_only_their_own_claims` (E017 never sees other employees' claims) and `test_a_call_with_no_asker_is_refused` (missing asker fails with error mentioning "asker").

---

**G2: No data leakage through errors or logs**  
**What must never happen:** Standard output must never contain claim data, employee IDs, or any internal details. The MCP protocol uses stdout for communication, so a single print() breaks the connection.

**How code enforces it:** 
- Use `logger.info()` or `logger.error()` for all logging (writes to stderr by default)
- Never use `print()` in the tool code
- Return JSON through the tool's return value, not via stdout

**Verified by:** All tests run successfully (if stdout were contaminated, MCP communication would fail).

---

**G3: Handle edge cases gracefully**  
**What must never happen:** The tool must not crash or expose internal errors when given unusual inputs.

**How code enforces it:**
- Missing asker: Raise an error with a clear message (FR1)
- Unknown employee: Return empty list `[]`, not an error (normal case: new employee with no claims yet)
- Malformed CSV: Let Python's csv module raise its standard error (would be caught by the MCP runtime)

**Verified by:** `test_an_unknown_employee_gets_no_claims` checks E999 (non-existent) returns `[]`.

---

## Testing Strategy

**Unit tests (all in `test_module3a.py`):**
- Tool registration: Verify the tool exists in the MCP server
- Security: One employee sees only their claims, never another's
- Sorting: Claims come newest first by expense_date
- Schema: Tool accepts no inputs (empty inputSchema)
- Fields: All expected fields present with correct formats
- Error handling: Call without asker fails with appropriate error
- Edge cases: Unknown employee returns empty list

**Integration tests:**
- `uv run tools_check.py --as E017` → shows EXP-0033 only
- `uv run tools_check.py --as E012` → shows EXP-0031 and EXP-0027 (E012's claims only)
- `uv run check.py` → all system checks pass

All tests must pass with real output quoted in the code-and-test-run stage checklist.
