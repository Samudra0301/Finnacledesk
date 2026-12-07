# Requirements: Module 5

## Goal

Implement four functions in `links.py` that create and validate signed approval links, and record the manager's decision exactly once. The signature prevents link forgery; the guarded UPDATE enforces "first click wins".

## Functional requirements

**R1. Sign a payload with HMAC-SHA256**  
`sign(payload, key)` returns the HMAC-SHA256 signature of the payload (UTF-8 bytes) using the secret key, as 64 lowercase hexadecimal characters. This signature proves the link came from the desk and hasn't been altered.

**R2. Build a signed token**  
`make_token(claim_id, decision, expires_at, key)` returns a token in the form `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts joined by dots. Example: `EXP-0035.approve.1800172800.c4cc7040...`.

**R3. Validate a token's form, signature and expiry**  
`check_token(token, key, now)` parses the token and returns `(outcome, claim_id, decision)`:
- **invalid**: wrong form (not four dot-separated parts; claim_id not matching `EXP-\d+`; decision not "approve" or "reject"; expiry not digits; signature not 64 hex characters), or the signature doesn't match the first three parts. Return `("invalid", "", "")`.
- **expired**: the signature is correct but `now >= expires_at`. Return `("expired", claim_id, decision)` with the token's claim_id and decision.
- **ok**: form, signature and expiry all pass. Return `("ok", claim_id, decision)`.

Use `hmac.compare_digest()` to compare signatures, never `==`, so the comparison time doesn't reveal how many characters matched (timing-attack protection).

**R4. Record the manager's decision exactly once**  
`record_decision(conn, claim_id, new_status)` runs one UPDATE statement that sets `status = new_status` and `decided_by = 'manager'` WHERE `claim_id` matches AND `status = 'manager_review'`. The row count tells whether this click was first: 1 means the claim was updated (this was the first click), 0 means nothing changed (someone already decided). Return `True` if the row count is 1, `False` otherwise. Don't commit; `approvals.py` owns the transaction.

## Guardrails

**G1. Prevent link forgery**  
Every token carries an HMAC-SHA256 signature made with a secret key. Changing a single character (the claim ID, the decision, the expiry, or the signature itself) breaks the signature, and `check_token()` returns "invalid". The key never leaves `approvals.py` and is never logged or committed to git.

**G2. Enforce "first click wins"**  
The guarded UPDATE includes `status = 'manager_review'` in the WHERE clause. Only a claim still waiting has this status. If the manager clicks Approve twice, or Approve and then Reject, the second click finds `status = 'approved'` or `status = 'rejected'` and changes nothing, even if both clicks arrive at the same moment. No separate read-then-write; the UPDATE is atomic.

**G3. Protect against timing attacks**  
Signature comparison uses `hmac.compare_digest()`, which takes constant time regardless of where the mismatch is. Using `==` would let an attacker measure how long the comparison takes and guess the signature byte by byte.

## How each requirement will be tested

**R1**: `test_the_signature_is_hmac_sha256_in_hex` calls `sign()` with known inputs and checks the output is 64 hex characters and matches the expected HMAC-SHA256. Different payloads and keys produce different signatures.

**R2**: `test_a_good_link_works` calls `make_token()` and verifies the returned token has four dot-separated parts starting with the claim_id and decision, and that `check_token()` returns `("ok", claim_id, decision)`.

**R3**: 
- `test_a_changed_letter_is_refused` changes one character in the token (in the signature, decision, claim_id or expiry) and checks that `check_token()` returns `("invalid", "", "")`.
- `test_a_link_signed_with_another_key_is_refused` makes a token with a different key and checks it's invalid.
- `test_a_badly_formed_token_is_refused` passes empty strings, tokens with the wrong number of parts, and nonsense, and checks all return `("invalid", "", "")`.
- `test_an_expired_link_is_refused` makes a token with `expires_at = NOW - 1` and checks `check_token()` returns `("expired", claim_id, decision)`. It also checks that `expires_at = NOW` is expired (the boundary).

**R4**:
- `test_the_first_click_records_the_decision` calls `record_decision()` on a claim with `status = 'manager_review'` and checks it returns `True` and the database row changes to `status = 'approved'` and `decided_by = 'manager'`.
- `test_a_second_click_changes_nothing` calls `record_decision()` twice (approve, then reject) and checks the second call returns `False` and the status stays "approved".
- `test_a_claim_that_is_not_waiting_is_never_changed` sets a claim's status to "refused" and checks `record_decision()` returns `False` and the status stays "refused".

The end-to-end test: `uv run approvals.py decide "<approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".
