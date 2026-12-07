# Requirements verification questions: Module 5

## 1. Invalid token handling: should check_token return claim_id and decision for expired tokens?

The docstring says: 'For "invalid", return "" for claim_id and decision.' It doesn't say what to return for "expired". The test `test_an_expired_link_is_refused` shows that for expired tokens, check_token returns the claim_id and decision.

**Options:**
A. For expired tokens, return the claim_id and decision (matches the test)  
B. For expired tokens, return empty strings like invalid tokens  
C. Other (please describe)

**Recommended:** A — the test shows expired tokens keep their claim_id and decision.

[Answer]: 

---

## 2. Token form validation: exact rules for claim_id format?

The docstring says claim IDs "look like EXP-0035". Should check_token enforce a strict pattern (EXP-\d+), or accept any non-empty claim_id in the first position?

**Options:**
A. Strict validation: claim_id must match the pattern `EXP-\d+`  
B. Lenient: accept any claim_id as long as the token has four dot-separated parts  
C. Check only that it's not empty  
D. Other (please describe)

**Recommended:** A — the docstring gives a specific example format, and the tests all use EXP-\d+.

[Answer]: 

---

## 3. Token parsing: how to handle tokens with extra dots?

If a token has more than three dots (like "EXP-0035.approve.1800172800.abc123.extra"), should check_token treat it as invalid, or only use the first four parts?

**Options:**
A. Invalid: reject tokens with more than three dots  
B. Lenient: use only the first four parts, ignore the rest  
C. Other (please describe)

**Recommended:** A — the token format is strictly defined as four parts.

[Answer]: 

---

## 4. Signature comparison: should we validate the signature is exactly 64 hex characters before compare_digest?

The rule says use hmac.compare_digest for security. Should we first check that the signature part is exactly 64 hex characters, or let compare_digest handle mismatches?

**Options:**
A. Validate first: check length and hex format before compare_digest  
B. No validation: pass whatever is there to compare_digest  
C. Other (please describe)

**Recommended:** A — the form check should catch bad signatures before we reach compare_digest. This keeps validation logic clear and fails early on obviously malformed tokens.

[Answer]: 

---

## 5. Expiry boundary: is a link valid exactly at its expiry timestamp?

The test `test_an_expired_link_is_refused` shows `check_token(token, KEY, NOW)` with expiry = NOW - 1 is expired, and expiry = NOW is also expired. This means "at or after" (>=), not just after (>).

**Options:**
A. Expired at or after: now >= expires_at means expired (matches the test)  
B. Expired only after: now > expires_at means expired  
C. Other (please describe)

**Recommended:** A — the test explicitly checks that expiry = NOW is expired, confirming the "at or after" rule.

[Answer]: 

---

## Assumptions

1. **Empty or whitespace-only tokens are invalid.** The test `test_a_badly_formed_token_is_refused` includes an empty string.

2. **Decision must be exactly "approve" or "reject".** The test `test_a_good_link_works` uses "approve", and the docstring specifies these two values.

3. **Expiry must be a valid integer.** Non-numeric expiry values make the token invalid.

4. **The signature is case-sensitive.** HMAC-SHA256 produces lowercase hex; we'll compare exactly.

5. **record_decision updates only the status and decided_by columns.** The test checks only these two columns change.

6. **A claim with decided_by already set means it was decided.** The guarded UPDATE only checks status = 'manager_review', which is enough because only waiting claims have that status.
