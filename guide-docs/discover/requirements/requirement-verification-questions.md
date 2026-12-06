# Requirements Verification Questions - Module 3a

## Question 1: Reading the asker
How should the tool identify who is asking for their claims?

**Options:**
A. Read `employee_id` from the tool's input arguments (what the AI model provides)  
B. Read `asker_id` from `ctx.request_context.meta` using `getattr()` (set by the desk)  
C. Read from a global variable set by the desk  
D. Parse it from the HTTP request headers  
E. Other (please describe)

**Recommended:** B  
**Reason:** The prompt states "Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`". The meta is set by the desk (mcp_runtime.py), never by the AI model, so the model can't trick the tool into returning someone else's data.

[Answer]:B

---

## Question 2: Tool inputs
What inputs should the tool accept?

**Options:**
A. One input: `employee_id` (the employee whose claims to fetch)  
B. Optional inputs: `employee_id`, `start_date`, `end_date` for filtering  
C. No inputs at all - the tool needs nothing from the model  
D. One input: `limit` (how many claims to return)  
E. Other (please describe)

**Recommended:** C  
**Reason:** The prompt states "Give the tool no inputs at all, so the model has no way to name an employee." This is the security requirement: if the model can't pass an employee_id, it can't ask for someone else's claims.

[Answer]:C

---

## Question 3: Validating empty inputs
How should we enforce that the tool accepts no inputs?

**Options:**
A. Don't validate - just don't use any parameters  
B. Use a Pydantic model with no fields to validate the (empty) input  
C. Check `len(arguments) == 0` at runtime  
D. Document it in the description only  
E. Other (please describe)

**Recommended:** B  
**Reason:** The prompt states "Check that with a Pydantic model that accepts no fields." This makes the input schema explicit and prevents accidental additions later.

[Answer]:B

---

## Question 4: Handling missing asker
What should happen if `ctx.request_context.meta` has no `asker_id`?

**Options:**
A. Return an empty list of claims  
B. Raise an error that says the asker is missing  
C. Default to a test employee like "E012"  
D. Log a warning and continue  
E. Other (please describe)

**Recommended:** B  
**Reason:** The prompt states "If there is no asker, raise an error that says so." The test `test_a_call_with_no_asker_is_refused` checks that this results in `isError=True` with "asker" in the message.

[Answer]:B

---

## Question 5: Sorting claims
In what order should claims be returned?

**Options:**
A. Oldest first (by expense_date)  
B. Newest first (by expense_date)  
C. Alphabetically by claim_id  
D. By submission date (submitted_on)  
E. Other (please describe)

**Recommended:** B  
**Reason:** The prompt states "returns the claims of the employee who is asking, newest first." The test `test_claims_come_newest_first` checks that E012's claims are ["EXP-0031", "EXP-0027"] in that order, with EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

[Answer]:B

---

## Question 6: Unknown employee handling
What should the tool return if the asker_id is valid but that employee has no claims?

**Options:**
A. Raise an error  
B. Return `None`  
C. Return an empty list `[]`  
D. Return `{"error": "No claims found"}`  
E. Other (please describe)

**Recommended:** C  
**Reason:** The test `test_an_unknown_employee_gets_no_claims` checks that `claims_for("E999") == []`. An employee with no claims is a normal case, not an error.

[Answer]:C

---

## Assumptions

1. **CSV file structure:** The `data/expense_claims.csv` file has headers and all the fields the test expects (claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on, decided_by).

2. **Date format:** Dates in the CSV are stored in YYYY-MM-DD format, which is what the tool should return.

3. **Amount format:** Amounts in the CSV are numbers (rupees), and should be returned as numbers, not strings.

4. **Status values:** The status field can be "approved", "pending", "rejected", or other values the Finance team uses.

5. **CSV encoding:** The file is UTF-8 encoded and can be read with Python's standard csv module.

6. **File location:** The CSV file is at `data/expense_claims.csv` relative to the project root, which is accessible from the MCP server.

7. **Logging:** Using Python's logging module with logger.info() or logger.error() writes to stderr by default, meeting the "log to stderr only" requirement.
