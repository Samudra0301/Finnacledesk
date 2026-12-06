# Test Report - Module 3a: The claims tool

## Unit Tests

**Command:** `uv run pytest tests/test_module3a.py -v`

**Result:** 7 passed in 14.90s

All unit tests passed:
- `test_the_tool_exists` - Verified tool is registered in MCP server
- `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
- `test_claims_come_newest_first` - E012's claims are newest-first (EXP-0031, EXP-0027)
- `test_each_claim_has_the_described_fields` - All 8 fields present with correct formats
- `test_the_tool_takes_no_inputs` - inputSchema has no properties (security requirement)
- `test_a_call_with_no_asker_is_refused` - Missing asker returns error mentioning "asker"
- `test_an_unknown_employee_gets_no_claims` - E999 returns empty list

---

## Integration Tests with tools_check.py

### Test 1: E017's claims

**Command:** `uv run tools_check.py --as E017`

**Result:** SUCCESS

```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": "4200",
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Verification:** ✓ Shows only EXP-0033 (E017's claim), no other employee's claims

---

### Test 2: E012's claims

**Command:** `uv run tools_check.py --as E012`

**Result:** SUCCESS

```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    ...
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    ...
  }
]
```

**Verification:** ✓ Shows only E012's two claims (EXP-0031 and EXP-0027), sorted newest first (Dec 2 before Nov 20)

---

## System Checks

**Command:** `uv run check.py`

**Result:** 8/8 checks passed

All checks passed:
- ✓ All .env settings have values
- ✓ GET / returns the chat page
- ✓ GET /api/employees returns staff list
- ✓ POST /api/chat returns reply, steps, usage
- ✓ Gemini answers test question
- ✓ LangSmith tracing is configured
- ✓ handle() returns a reply
- ✓ Handbook index exists

---

## Summary

All validation criteria met:
1. ✓ Unit tests: 7 passed
2. ✓ E017 check: Shows EXP-0033 only
3. ✓ E012 check: Shows EXP-0031 and EXP-0027 (E012's claims only)
4. ✓ System checks: 8/8 passed

The tool works correctly:
- **Security:** Employees see only their own claims (asker_id from system, not model)
- **No inputs:** Tool accepts no arguments, preventing the model from naming an employee
- **Complete data:** All 8 fields present in correct formats (dates YYYY-MM-DD, amounts in rupees)
- **Proper sorting:** Claims are newest-first by expense_date
- **Error handling:** Missing asker raises clear error; unknown employee returns empty list
- **MCP protocol:** Logs to stderr only, never prints to stdout
