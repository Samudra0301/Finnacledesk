# Code Generation Plan - Module 1: Gemini API Call

## Implementation Steps

### Step 1: Add the retry decorator to call_gemini()
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` above the function definition (below the existing `@traceable` decorator)
- [x] This decorator will automatically retry the function on any exception, up to 3 times total, waiting exponentially between attempts

**Why:** Tenacity's retry decorator handles all the retry logic automatically. We don't need to write try-catch loops or manual retry counting.

### Step 2: Record the start time
- [x] At the very start of the function body, call `start_time = time.time()` to capture when execution begins
- [x] This must be the first line so we measure the total duration including all retries

**Why:** We need to report how long the entire operation took, including wait times between retries.

### Step 3: Create the Gemini client
- [x] Call `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client instance
- [x] The API key comes from the environment variable (already loaded by `load_dotenv()` at module level)

**Why:** The Gemini client needs the API key to authenticate with Google's servers. We get it from the environment to keep it out of the code.

### Step 4: Call Gemini's generate_content API
- [x] Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Store the result in a variable named `response`

**Why:** This is the actual API call that sends our message to Gemini and gets back the AI's response. We wrap the system instruction in a config object as required by the API.

### Step 5: Extract the reply text
- [x] Get the text with `reply_text = response.text if hasattr(response, 'text') and response.text else ""`
- [x] If the response has no text or the text attribute is missing, use an empty string

**Why:** The docstring says to return "" if there's no answer text. Some responses might not have text (empty responses).

### Step 6: Extract token counts from usage_metadata
- [x] Read the usage metadata: `usage = response.usage_metadata`
- [x] Create the token dict: `token_counts = {"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`

**Why:** These are the real token counts that Gemini charges for. We must read them from the response, never calculate them ourselves. LangSmith uses these for cost tracking.

### Step 7: Calculate duration
- [x] Record end time: `end_time = time.time()`
- [x] Calculate duration: `duration = end_time - start_time`

**Why:** This gives us the total seconds from start to finish, including any retries that happened.

### Step 8: Return the result dictionary
- [x] Return a dict with three keys: `{"reply": reply_text, "usage_metadata": token_counts, "duration": duration}`

**Why:** The handler expects this exact structure. The `@traceable` decorator will automatically extract the usage_metadata for LangSmith.

### Step 9: Handle exhausted retries
- [x] Wrap steps 3-8 in a try-except block
- [x] After the retry decorator exhausts all attempts, catch `Exception` and raise `GeminiAPIError("Gemini API failed after 3 attempts")`

## Code Structure

```
@traceable(...)                           # Already present - don't modify
@retry(stop=..., wait=...)                # Step 1 - add this
def call_gemini(message_text, system_instruction):
    start_time = time.time()              # Step 2
    
    try:
        client = genai.Client(...)         # Step 3
        config = types.GenerateContentConfig(...) # Step 4
        response = client.models.generate_content(...) # Step 4
        
        reply_text = response.text if ... else "" # Step 5
        
        usage = response.usage_metadata    # Step 6
        token_counts = {...}               # Step 6
        
        end_time = time.time()             # Step 7
        duration = end_time - start_time   # Step 7
        
        return {...}                       # Step 8
        
    except Exception as e:                 # Step 9
        raise GeminiAPIError(...)          # Step 9
```

## Verification After Implementation

- Run `uv run pytest tests/test_module1.py` - all tests must pass
- Visually confirm the `@traceable` decorator line is unchanged
- Confirm only the function body changed, nothing else in the file
