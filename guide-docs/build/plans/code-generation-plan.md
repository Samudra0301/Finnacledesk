# Code generation plan: Module 5

## Steps

- [x] **Step 1:** Import `hmac` and `hashlib` at the top of `links.py`.

- [x] **Step 2:** Implement `sign(payload, key)`:
  - Create an HMAC object using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`.
  - Return the hex digest as a lowercase string with `.hexdigest()`.

- [x] **Step 3:** Implement `make_token(claim_id, decision, expires_at, key)`:
  - Build the payload by joining the first three parts: `f"{claim_id}.{decision}.{expires_at}"`.
  - Call `sign(payload, key)` to get the signature.
  - Return the four-part token: `f"{payload}.{signature}"`.

- [x] **Step 4:** Implement `check_token(token, key, now)` — form validation:
  - Strip whitespace from the token.
  - Split on dots; if the result isn't exactly 4 parts, return `("invalid", "", "")`.
  - Extract `claim_id`, `decision`, `expiry_str`, and `sig` from the parts.
  - Validate `claim_id` matches the pattern `EXP-\d+` using a regex or manual check.
  - Validate `decision` is exactly "approve" or "reject".
  - Validate `expiry_str` is all digits (use `.isdigit()`).
  - Validate `sig` is exactly 64 characters and all are hex digits (0-9, a-f).
  - If any validation fails, return `("invalid", "", "")`.

- [x] **Step 5:** Implement `check_token(token, key, now)` — signature validation:
  - Rebuild the payload from the first three parts: `f"{claim_id}.{decision}.{expiry_str}"`.
  - Compute the expected signature by calling `sign(payload, key)`.
  - Compare `sig` with the expected signature using `hmac.compare_digest(sig, expected_sig)`.
  - If they don't match, return `("invalid", "", "")`.

- [x] **Step 6:** Implement `check_token(token, key, now)` — expiry validation:
  - Convert `expiry_str` to an integer.
  - If `now >= expires_at`, return `("expired", claim_id, decision)`.
  - Otherwise, return `("ok", claim_id, decision)`.

- [x] **Step 7:** Implement `record_decision(conn, claim_id, new_status)`:
  - Execute an UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`.
  - The parameters are `(new_status, "manager", claim_id, "manager_review")`.
  - Get the row count from `conn.execute(...).rowcount`.
  - Return `True` if rowcount is 1, `False` otherwise.
  - Do not call `conn.commit()`.

- [x] **Step 8:** Run `uv run pytest tests/test_module5.py` and verify all tests pass.

- [x] **Step 9:** Run `uv run pytest` to ensure all earlier module tests still pass.

- [x] **Step 10:** Run `uv run approvals.py list` to check if RC-10 (or any claim) is waiting. If the list is empty, file RC-10 first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`. Verify the list shows an Approve and Reject link.

- [x] **Step 11:** Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved".

- [x] **Step 12:** Run the same decide command again and verify it prints "Decision already recorded".

- [x] **Step 13:** Run `uv run check.py` and verify every line passes.

- [x] **Step 14:** Write a short test report quoting the real terminal output from steps 8-13.
