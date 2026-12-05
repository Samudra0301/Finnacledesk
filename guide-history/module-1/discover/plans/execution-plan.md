# Execution Plan - Module 1: Gemini API Call

## Overview

This module implements one function: `call_gemini()` in the existing `gemini_client.py` file. No other application files will change. The function will make an API call to Google Gemini, handle retries with exponential backoff, and return the response with accurate token counts.

## Files to Change

### 1. `gemini_client.py`
**Current State:** The file exists with imports, constants, error class, and the `@traceable` decorator in place. The `call_gemini()` function body raises `NotImplementedError`.

**Changes:** Fill in the body of `call_gemini()` to:
- Measure total duration (start to finish)
- Create a Gemini client with the API key from environment
- Use tenacity's `@retry` decorator for retry logic (3 attempts, exponential backoff)
- Call Gemini's `generate_content()` with the model, message, and system instruction
- Extract the reply text (or empty string if none)
- Extract token counts from `usage_metadata`
- Return a dict with reply, usage_metadata, and duration
- Catch all exceptions after retries exhausted and raise `GeminiAPIError`

**Why:** This is the only file that needs implementation work for Module 1.

## Tests to Write

No new test files are needed. The existing `tests/test_module1.py` is locked and contains all required tests:
- Test answer is returned
- Test real token counts are read from response
- Test message and instruction are sent correctly
- Test duration is reported
- Test failures are retried
- Test giving up after 3 attempts

These tests use a fake Gemini client, so they don't need a real API key.

## Tests to Run

1. `uv run pytest tests/test_module1.py` - All unit tests must pass (live test skipped without RUN_LIVE=1)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - Real API call must return reply with token counts > 0
3. `uv run check.py` - All 7 checks must pass, including Gemini API and handler function checks

## What We Will NOT Do

- **Not changing** `handler.py`, `main.py`, `ask.py`, `check.py`, or any files in `ui/`
- **Not changing** the locked test file `tests/test_module1.py`
- **Not adding** conversation history support (that's Module 3)
- **Not adding** image support (future module)
- **Not adding** streaming responses
- **Not modifying** the `@traceable` decorator or its parameters
- **Not changing** library versions in `pyproject.toml`

## Validation

After implementation:
1. All unit tests pass
2. Real API call through `ask.py` succeeds
3. All `check.py` validations pass
4. Visual inspection confirms `@traceable` decorator unchanged
5. Key check on staged files finds no API keys in code

## Effort Estimate

This is a small, focused change:
- One function body to implement (~30 lines of code)
- No new files to create
- No dependencies to add (all imports already present)
- Tests already written and locked
