# Module 4 Execution Plan

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body.

**Why:** This is the only application code change. The function signature and docstring are already correct; I'm implementing the three rules inside the function.

**Order:** This is the only file, so there's no dependency order.

## Tests to Write

**No new tests.** The locked tests in `tests/test_module4.py` already cover:
- All three rules (meal limit, deadline, duplicate)
- Boundary cases (exactly at limit, exactly 30 days)
- Rule precedence (duplicate wins over deadline)
- Unknown grade behavior
- Check structure

If I wanted to add extra tests (for example, testing with an empty earlier_claims list, or multiple earlier claims from different vendors), I would create `tests/test_module4_extra.py`. But the locked tests are sufficient for this module.

## What This Plan Does Not Do

- **Does not change** `claim_decision.py`, `tests/test_module4.py`, or any other given file.
- **Does not add** validation of the input format (the calling code handles that).
- **Does not add** logging or error messages (the function returns structured data; the calling code presents it).
- **Does not handle** categories other than meals (AUTO-001 in the calling code handles that).

## Work Units

This is one unit of work:
1. Implement `decide_claim()` with the three rules
2. Run the tests
3. Run the integration check with `ask.py`
4. Run `check.py`
