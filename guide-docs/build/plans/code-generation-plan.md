# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Add the retry decorator
- [x] Add `@retry` decorator above the function definition (below the existing `@traceable` line)
- [x] Configure with `stop=stop_after_attempt(3)` - maximum 3 attempts total
- [x] Configure with `wait=wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between attempts
- [x] Import `retry` from tenacity at the top (already imported)

**Why:** This handles the retry logic automatically. If generate_content() raises an exception, tenacity will catch it, wait, and try again up to 3 times total.

### Step 2: Start timing for duration measurement
- [x] Record start time using `time.time()` at the beginning of the function
- [x] Import `time` at the top (already imported)

**Why:** We need to measure total duration including all retry attempts, so we start the timer before any API calls.

### Step 3: Create the Gemini client
- [x] Create client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Do this inside the function so each attempt gets a fresh client

**Why:** The API key comes from the environment variable (never hardcoded). Creating the client inside the function keeps the code clean.

### Step 4: Build the config object
- [x] Create config using `types.GenerateContentConfig(system_instruction=system_instruction)`

**Why:** The system_instruction parameter tells Gemini its role ("You are FinnacleDesk..."). This comes from handler.py.

### Step 5: Call Gemini's API
- [x] Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Store the response in a variable

**Why:** This is the actual API call that sends the user's question to Gemini and gets back an answer.

### Step 6: Extract the reply text
- [x] Get text from `response.text`
- [x] Handle the case where text might be None or empty - use `or ""` to default to empty string

**Why:** Sometimes responses might be empty. We return "" instead of None so the handler gets a consistent string type.

### Step 7: Extract token counts from usage_metadata
- [x] Read `response.usage_metadata.prompt_token_count` as input_tokens
- [x] Read `response.usage_metadata.candidates_token_count` as output_tokens
- [x] Read `response.usage_metadata.total_token_count` as total_tokens
- [x] Build usage_metadata dict with these three values

**Why:** These are the real token counts Gemini bills for. LangSmith reads these from our return value to calculate costs. Never estimate or calculate these ourselves.

### Step 8: Calculate duration
- [x] Record end time using `time.time()`
- [x] Calculate duration as `end_time - start_time`

**Why:** This gives total latency including any retries and waits, which is what matters to the user experience.

### Step 9: Return the result dict
- [x] Return dict with three keys:
  - `"reply"`: the extracted text
  - `"usage_metadata"`: dict with input_tokens, output_tokens, total_tokens
  - `"duration"`: the calculated duration
  
**Why:** This structure matches what handler.py expects and what the @traceable decorator needs for LangSmith tracing.

### Step 10: Handle retry exhaustion
- [x] Wrap the main logic in try-except
- [x] Catch any exception that escapes all retry attempts
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Why:** After 3 failed attempts, tenacity will raise the last exception. We catch it and convert to our custom error type with a clear message. The handler converts this to a friendly user message.

## Code Structure

```python
@traceable(...)  # existing, don't change
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # existing docstring
    start_time = time.time()
    
    try:
        # Create client and config
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        config = types.GenerateContentConfig(system_instruction=system_instruction)
        
        # Call API
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=config
        )
        
        # Extract data
        reply = response.text or ""
        usage = response.usage_metadata
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Return result
        return {
            "reply": reply,
            "usage_metadata": {
                "input_tokens": usage.prompt_token_count,
                "output_tokens": usage.candidates_token_count,
                "total_tokens": usage.total_token_count
            },
            "duration": duration
        }
    except Exception as e:
        # After all retries exhausted
        raise GeminiAPIError("Gemini API unavailable after 3 attempts") from e
```

## Testing After Implementation

After writing the code, immediately test in this order:

1. **Run unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: 6 passed, 1 skipped
   - If any fail, check the error message and fix before proceeding

2. **Run CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON output with reply text and usage.total_tokens > 0
   - If it fails, check the error and ensure GEMINI_API_KEY is set in .env

3. **Run full check:** `uv run check.py`
   - Expected: 7/7 checks PASS
   - If any fail, review which check failed and fix the issue

4. **Test the chat route:** This is included in check.py, but verify the output shows real tokens
