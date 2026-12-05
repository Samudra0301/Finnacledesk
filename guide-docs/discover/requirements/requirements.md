# Requirements - Module 1: Gemini API Call

## Goal

Implement the `call_gemini()` function that sends a question to Google's Gemini AI model and returns the answer with accurate token usage information. The function must be reliable (retry on failure) and cost-transparent (report exact tokens that Gemini charges).

## Functional Requirements

### FR1: Send Question and Get Answer
The function accepts a text message and system instruction, sends them to Gemini's API, and returns the AI's reply text.

**How:** Create a Gemini client with the API key from environment variables, call `generate_content()` with the model name, message text, and system instruction wrapped in a `GenerateContentConfig` object.

**Test:** Unit test sends "Hi" with "Be brief." instruction and verifies the response has a "reply" field with text content.

### FR2: Report Real Token Counts
The function returns the exact token counts that Gemini reports: input tokens (prompt), output tokens (response), and total tokens.

**How:** Read `usage_metadata` from Gemini's response object and extract `prompt_token_count`, `candidates_token_count`, and `total_token_count`. Map these directly to `input_tokens`, `output_tokens`, and `total_tokens` in the returned dictionary.

**Test:** Unit test verifies the returned `usage_metadata` dict contains all three token counts as integers greater than zero. The test with fake Gemini checks the values match what the fake returns (12, 5, 17).

### FR3: Retry on Failure
If the API call fails (network error, rate limit, server busy), retry up to 3 times total with increasing wait times between attempts.

**How:** Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. This creates waits of approximately 1 second, 2 seconds, then 4 seconds between attempts.

**Test:** Unit test with fake Gemini simulates one failure followed by success, verifies the function makes 2 calls total. Another test simulates 5 failures, verifies exactly 3 attempts are made before raising GeminiAPIError.

### FR4: Report Total Duration
The function returns how long the entire operation took, including all retry attempts and wait times.

**How:** Record start time with `time.time()` before the retry logic begins, record end time after success or final failure, return the difference in seconds as a float.

**Test:** Unit test verifies the returned "duration" is a number (int or float) and is greater than or equal to zero.

### FR5: Raise Error After All Retries Fail
If all 3 attempts fail, raise a `GeminiAPIError` with a brief message so the handler can show a friendly error to the user.

**How:** Let tenacity exhaust all retries, catch any remaining exception, and raise `GeminiAPIError("Gemini API failed after 3 attempts")`.

**Test:** Unit test with fake Gemini that always fails verifies `GeminiAPIError` is raised and exactly 3 attempts were made.

## Guardrails

### G1: Never Expose the API Key
The API key must stay in the `.env` file and never appear in logs, error messages, test output, or any committed code.

**How:** Read the key with `os.getenv("GEMINI_API_KEY")` only. Never print it, never log it, never write it to any file. The logger for httpx is already set to WARNING level to suppress request details.

**Test:** Manual check at Finish stage: grep staged files for key patterns, must find nothing.

### G2: Never Invent Token Counts
Token counts must come from Gemini's response metadata, never calculated or estimated by our code.

**How:** Only read the three fields from `response.usage_metadata`. Never count tokens in the text ourselves.

**Test:** Unit test asserts token values exactly match what fake Gemini returns, with a comment: "Read the counts from the response's usage_metadata; never make them up."

### G3: Preserve LangSmith Tracing
The `@traceable` decorator must remain unchanged so LangSmith can track AI costs correctly.

**How:** Don't modify or remove the decorator line. Return the usage_metadata with the exact key name "usage_metadata" so LangSmith can extract it automatically.

**Test:** Visual inspection that the decorator line is unchanged. `check.py` verifies LangSmith environment variables are set.

## Success Criteria

1. All unit tests in `tests/test_module1.py` pass
2. `uv run ask.py` with a real question returns a reply with token counts > 0
3. `uv run check.py` shows PASS for all checks including Gemini API and handler function
