# Execution Plan - Module 3a: The claims tool

## Files to Change

### 1. `finnacle_mcp_server/server.py` - Add `get_my_expense_claims` tool
**Current state:** Has `search_handbook` tool as a pattern to follow  
**Changes needed:**
- Define an empty Pydantic model for input validation (no fields)
- Add `@mcp.tool()` decorated function `get_my_expense_claims`
- Read asker_id from `ctx.request_context.meta` using `getattr()`
- Raise error if no asker_id present
- Read `data/expense_claims.csv` and filter to asker's claims
- Sort by expense_date descending (newest first)
- Return as JSON string with all claim fields
- Write comprehensive docstring for the AI model (what it returns, field formats, no input)
- Use logger for any diagnostic output (never print)

**Why this order:** This is the only file that changes in this module. The tool is self-contained and follows the existing `search_handbook` pattern.

---

## Tests to Write

**No new test files needed.** The locked `tests/test_module3a.py` covers:
- `test_the_tool_exists` - tool is registered in MCP server
- `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
- `test_claims_come_newest_first` - E012's claims are newest-first order
- `test_each_claim_has_the_described_fields` - all 8 fields present
- `test_the_tool_takes_no_inputs` - inputSchema has no properties
- `test_a_call_with_no_asker_is_refused` - missing asker returns error
- `test_an_unknown_employee_gets_no_claims` - E999 returns empty list

---

## What We Will NOT Do

**No changes to:**
- `mcp_runtime.py` - already passes asker_id in _meta correctly
- `handler.py` - Module 3b will add agent logic to call tools
- `tests/test_module3a.py` - locked, cannot be modified
- `data/expense_claims.csv` or `data/employees.csv` - given data files
- Library versions - `mcp` stays at 1.30.0 as pinned

**No new features:**
- No filtering by date range, status, or category (tool returns all claims)
- No pagination or limit (small dataset, return all)
- No aggregate calculations (total amount, count) - the AI can do that from the data
- No claim submission or modification (read-only tool)
- No access to other employees' data (security boundary)

**Why:** The module scope is narrow: one secure, read-only tool that returns raw claim data for the asker only. The AI agent (Module 3b) will decide when to call it.

---

## Integration Points

**How this tool fits:**

1. **MCP Server architecture:**
   - FastMCP registers the tool with `@mcp.tool()` decorator
   - The tool's docstring becomes its description for the AI model
   - Input validation happens automatically via Pydantic
   - Return value (JSON string) goes to the MCP client

2. **Security flow:**
   - Desk receives question from employee E012 via web UI
   - `mcp_runtime.py` opens MCP session and calls tool with `meta={"asker_id": "E012"}`
   - Tool reads `ctx.request_context.meta.asker_id` → "E012"
   - Tool filters claims where `employee_id == "E012"`
   - Only E012's claims are returned to the AI and shown to E012

3. **Data flow:**
   - CSV file: `data/expense_claims.csv` (filesystem)
   - Tool: reads CSV, filters, sorts, converts to list of dicts
   - JSON: serialized and returned to MCP client
   - Runtime: parses JSON and returns to agent (Module 3b) or test

**Testing flow:**
- Unit tests: Use `mcp_runtime.run_with_mcp()` to start real MCP server, call tool
- Integration tests: Use `tools_check.py` CLI to call tool as specific employee
- System check: `check.py` verifies entire desk still works

---

## Validation Steps

After implementing the tool:

1. **Unit tests:** `uv run pytest tests/test_module3a.py` - all pass
2. **E017 check:** `uv run tools_check.py --as E017` - shows EXP-0033 only
3. **E012 check:** `uv run tools_check.py --as E012` - shows EXP-0031 and EXP-0027
4. **System check:** `uv run check.py` - all checks pass

All four must succeed with real output before the module is complete.
