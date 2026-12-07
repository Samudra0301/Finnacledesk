# Execution plan: Module 5

## Files to change

**links.py** (the only file that changes)
- Replace the `NotImplementedError` in `sign()` with HMAC-SHA256 logic using `hmac.new()` and `hashlib.sha256`.
- Replace the `NotImplementedError` in `make_token()` with string formatting: build the payload from the first three arguments, sign it, and return the four-part token.
- Replace the `NotImplementedError` in `check_token()` with token parsing and validation: split on dots, validate each part's form (claim_id pattern, decision value, expiry digits, signature hex), check the signature with `hmac.compare_digest()`, check the expiry, and return the appropriate outcome tuple.
- Replace the `NotImplementedError` in `record_decision()` with a guarded UPDATE statement using the connection's `execute()` method, check the row count with `rowcount`, and return `True` or `False`.

## Tests to run

1. `uv run pytest tests/test_module5.py` — the locked tests for this module's four functions.
2. `uv run pytest` — all tests, including earlier modules, to ensure nothing broke.
3. `uv run approvals.py list` — shows waiting claims with their signed links (requires RC-10 to be filed as E013 if no claim is waiting).
4. `uv run approvals.py decide "<approve link>"` — records the decision and prints "Decision recorded: approved".
5. Run the same decide command again — prints "Decision already recorded".
6. `uv run check.py` — the project's style and correctness checks.

## What we will not do

- We will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (all given and locked).
- We will not add web routes or HTML (the pages already exist in `approval_pages.py`).
- We will not change how the secret key is stored or loaded (that's `approvals.py`'s job).
- We will not add logging or print statements in the four functions (they return values only).
- We will not write extra test files unless a test idea comes up during implementation (the locked tests cover the contract fully).
