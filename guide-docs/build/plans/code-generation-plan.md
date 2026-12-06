# Code Generation Plan - Module 3a: The claims tool

## Step 1: Define the empty input model
- [x] Add a Pydantic `BaseModel` class named `GetMyExpenseClaimsInput` with no fields
- [x] This enforces that the tool accepts no arguments from the AI model

**Why this structure:** An empty Pydantic model makes the "no inputs" requirement explicit in code and prevents accidental additions later. The MCP framework uses this to generate the inputSchema.

---

## Step 2: Implement the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Write comprehensive docstring for the AI model describing:
  - What the tool returns (employee's own expense claims)
  - That it takes no input
  - The fields in each claim and their formats (dates YYYY-MM-DD, amounts in rupees)
  - That claims are sorted newest first

**Why this structure:** The docstring is what the AI model sees, so it must be complete and accurate. The function signature (only `ctx` parameter) matches the empty input model.

---

## Step 3: Read and validate the asker
- [x] Use `getattr(ctx.request_context.meta, "asker_id", None)` to read who is asking
- [x] If asker_id is None, raise an error with message mentioning "asker"
- [x] Log the asker_id using `logger.info()` for diagnostics

**Why this structure:** The asker comes from the system (_meta), never from the model. Using getattr() safely handles missing _meta. Raising an error prevents the tool from running without identity.

---

## Step 4: Load and filter the claims data
- [x] Import Python's csv module
- [x] Open `data/expense_claims.csv` and read it with csv.DictReader
- [x] Filter rows where `employee_id` matches the asker_id
- [x] Handle the case where the employee has no claims (return empty list)

**Why this structure:** DictReader automatically converts CSV rows to dicts with field names as keys. Filtering early (while reading) is more efficient than loading all claims first.

---

## Step 5: Sort claims newest first
- [x] Sort the filtered claims by `expense_date` in descending order
- [x] Use Python's `sorted()` with `key=lambda c: c["expense_date"]` and `reverse=True`

**Why this structure:** The expense_date format (YYYY-MM-DD) sorts correctly as strings. Newest first matches how people think about recent expenses.

---

## Step 6: Return as JSON
- [x] Convert the sorted list of claim dicts to JSON using `json.dumps()`
- [x] Use `ensure_ascii=False` to properly handle any non-ASCII characters in vendor names
- [x] Return the JSON string

**Why this structure:** The MCP protocol expects tools to return strings. JSON is the standard format for structured data. The ensure_ascii=False parameter properly handles Unicode (₹ symbol, Indian names).

---

## Step 7: Run tests
- [x] Run `uv run pytest tests/test_module3a.py -v` to verify all unit tests pass
- [x] Check that all 7 tests pass with no errors

---

## Step 8: Test with tools_check.py
- [x] Run `uv run tools_check.py --as E017` and verify it shows EXP-0033 only
- [x] Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 and EXP-0027
- [x] Verify no cross-contamination (E017 never sees E012's claims)

---

## Step 9: Run system checks
- [x] Run `uv run check.py` to verify all system checks pass
- [x] Verify the MCP server still works correctly

---

## Technical Details

**For reading the asker:**
```python
# ctx.request_context.meta is an object, not a dict
asker_id = getattr(ctx.request_context.meta, "asker_id", None)
if not asker_id:
    raise ValueError("No asker_id in request metadata")
```

**For the empty input model:**
```python
class GetMyExpenseClaimsInput(BaseModel):
    """Input validation for get_my_expense_claims (accepts no fields)."""
    pass  # No fields - the model cannot pass any arguments
```

**For reading and filtering the CSV:**
```python
import csv
from pathlib import Path

csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
claims = []
with open(csv_path, "r", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["employee_id"] == asker_id:
            claims.append(row)
```

**For sorting:**
```python
# Sort by expense_date descending (newest first)
claims_sorted = sorted(claims, key=lambda c: c["expense_date"], reverse=True)
```

**For logging (not printing):**
```python
logger.info(f"get_my_expense_claims called by {asker_id}")
# Never use print() - it breaks MCP stdout protocol
```

---

## Validation Criteria

After completing all steps, verify:

1. ✓ All unit tests pass (7 passed, 0 failed)
2. ✓ E017 sees only EXP-0033
3. ✓ E012 sees only EXP-0031 and EXP-0027 (newest first)
4. ✓ System checks all pass

If any validation fails, debug and fix before proceeding to the Finish stage.
