# Requirement Verification Questions - Module 1

## Question 1: Error Handling Scope
When a Gemini API call fails (network error, rate limit, etc.), which exceptions should trigger a retry?

**Options:**
- A. Only catch `RuntimeError` exceptions
- B. Catch all exceptions and retry on any failure
- C. Catch broad exceptions but let tenacity's retry decorator handle the logic
- D. Other (please describe)

**Recommended:** C - Let tenacity handle retry logic for any exception during the generate_content call. This is simpler and covers all transient failures (network issues, rate limits, timeouts).

**Reason:** Tenacity's decorator will automatically retry on any exception from the wrapped code block, which is what we want for resilience.

[Answer]:C

---

## Question 2: Response Text Extraction
If Gemini returns a response but the text field is empty or missing, what should `call_gemini()` return?

**Options:**
- A. Return an empty string "" for the reply field
- B. Raise a GeminiAPIError
- C. Return None for the reply field
- D. Other (please describe)

**Recommended:** A - Return an empty string "". The docstring says `reply: the answer's text ("" if there is none)`, so this matches the specification.

**Reason:** The spec explicitly says to return "" when there's no text, and handler.py expects a string.

[Answer]:A

---

## Question 3: Duration Measurement
Should the duration include the time spent in retry attempts, or only the final successful call?

**Options:**
- A. Only measure the final successful call
- B. Measure total time including all retry attempts and waits
- C. Report both total time and successful call time separately
- D. Other (please describe)

**Recommended:** B - Measure total time including retries. The docstring says "the seconds the call took, including any retries."

**Reason:** The spec explicitly mentions "including any retries", so we measure from start to finish.

[Answer]:B

---

## Question 4: Retry Wait Times
The requirement says "waiting a little longer each time" with the example `wait_exponential(multiplier=1, min=1, max=4)`. Should we use these exact parameters?

**Options:**
- A. Yes, use exactly `multiplier=1, min=1, max=4`
- B. Use different values that still create exponential backoff
- C. Use a fixed wait time instead
- D. Other (please describe)

**Recommended:** A - Use the exact parameters given in the rules. This creates waits of approximately 1s, 2s, 4s.

**Reason:** The prompt provides specific parameters to use, so we should follow them exactly.

[Answer]:A

---

## Question 5: Token Count Mapping
The response has `prompt_token_count`, `candidates_token_count`, `total_token_count`, and we need to return `input_tokens`, `output_tokens`, `total_tokens`. Should we map them directly?

**Options:**
- A. Yes: prompt→input, candidates→output, total→total
- B. Calculate input and output ourselves from the text
- C. Only return total_tokens
- D. Other (please describe)

**Recommended:** A - Direct mapping as specified in the docstring: prompt_token_count becomes input_tokens, candidates_token_count becomes output_tokens.

**Reason:** The spec explicitly tells us to "read from the response's usage_metadata (prompt_token_count, candidates_token_count, total_token_count)".

[Answer]:A

---

## Assumptions

1. **API Key Validity**: We assume the GEMINI_API_KEY in .env is valid. If it's invalid, all 3 retries will fail and we'll raise GeminiAPIError.

2. **Response Structure**: We assume Gemini's response object has a `.text` attribute for the content and `.usage_metadata` with the token count fields.

3. **LangSmith Integration**: The existing `@traceable` decorator will automatically pick up the "usage_metadata" key from our returned dict because that's how LangSmith extracts token information.

4. **Error Message**: When all retries fail, we'll raise GeminiAPIError with a brief message like "Gemini API failed after 3 attempts" rather than including the underlying exception details.

5. **Timing Precision**: We'll use Python's `time.time()` for duration measurement, returning seconds as a float with reasonable precision.
