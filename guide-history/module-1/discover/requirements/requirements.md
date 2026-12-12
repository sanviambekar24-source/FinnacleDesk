# Requirements - Module 1: The Gemini Call

## Goal

Implement the `call_gemini()` function that sends a user's question to Google's Gemini API and returns the answer with accurate token counts. The function must handle temporary failures by retrying, and must report the real token usage so LangSmith can calculate cost accurately.

## Functional Requirements

### FR1: Send question to Gemini and return answer
The function must call Gemini's API using the `google-genai` library with these parameters:
- Create a client with the API key from the GEMINI_API_KEY environment variable
- Use MODEL_NAME ("gemini-3.5-flash-lite") as the model
- Pass message_text as the contents parameter
- Pass system_instruction through GenerateContentConfig

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct model and parameters are sent.

### FR2: Return accurate token counts from the response
The function must read three token counts from the response's usage_metadata and return them in a dict:
- input_tokens (from prompt_token_count)
- output_tokens (from candidates_token_count)  
- total_tokens (from total_token_count)

These numbers come directly from Gemini's billing system. Never estimate or calculate them.

**Test:** `test_it_returns_the_real_token_counts` verifies the counts match what Gemini returned, not invented values.

### FR3: Return the answer text
Extract the text from the response and return it as the "reply" field. If the response has no text or empty text, return an empty string.

**Test:** `test_it_returns_the_answer` checks that the reply field contains Gemini's text.

### FR4: Measure total duration including retries
Track the time from when the function starts until it returns, including all retry attempts and wait times. Return this as "duration" in seconds.

**Test:** `test_it_reports_how_long_the_call_took` verifies duration is a number >= 0.

### FR5: Retry failed calls up to 3 attempts
If the API call raises any exception, try again. Allow 3 attempts total, waiting longer between each try (exponential backoff: 1s, 2s, 4s max). Use tenacity's retry decorator with:
- `stop_after_attempt(3)` - maximum 3 attempts including the first
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between attempts

**Test:** `test_a_failure_is_retried` sends one failure then success, expecting 2 total calls.

### FR6: Raise GeminiAPIError after 3 failures
If all 3 attempts fail, raise a GeminiAPIError with the message "Gemini API unavailable after 3 attempts". The handler will convert this to a friendly user message.

**Test:** `test_it_gives_up_after_three_attempts` sends 5 failures and expects exactly 3 attempts before the exception.

### FR7: Return dict with three fields
The function must return a dictionary with:
```python
{
    "reply": str,  # answer text, or "" if none
    "usage_metadata": {
        "input_tokens": int,
        "output_tokens": int,
        "total_tokens": int
    },
    "duration": float  # seconds, including retries
}
```

**Test:** All tests verify this structure. The @traceable decorator reads usage_metadata to log costs.

## Guardrails

### G1: Never expose the API key
The key must only be read from the environment variable. It must never be logged, printed, returned in a response, or written to any file. The key stays in .env only.

**Enforcement:** 
- Use `os.getenv("GEMINI_API_KEY")` to read the key
- Pass it directly to genai.Client without storing in a variable
- The finish stage runs a git check to ensure no keys are staged

**Test:** Visual inspection of code and the git key check at Finish stage: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### G2: Preserve the @traceable decorator
The @traceable line above call_gemini() must not be modified. It sends call metadata to LangSmith for cost tracking and debugging. Changing it would break the tracing integration.

**Enforcement:** Only edit the function body, not the decorator or signature.

**Test:** Visual inspection that the @traceable line in gemini_client.py remains unchanged.

### G3: Don't modify locked files
The test file tests/test_module1.py and all given files (handler.py, main.py, ask.py, check.py, ui/) must not be changed. The module is scoped to only the call_gemini() function body.

**Enforcement:** Only modify gemini_client.py (the function body of call_gemini).

**Test:** Git diff will show only gemini_client.py changed when the work is done.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all 7 tests must pass. The live test is skipped (requires RUN_LIVE=1).

2. **Integration test via CLI:** `uv run ask.py "What is FinnacleDesk?" --as E012` must print a JSON response with a reply and usage showing token counts > 0.

3. **Full system check:** `uv run check.py` must show PASS for all 7 checks, including the Gemini API check and handler function check.

4. **Key safety:** The git staged file check must find no API keys before commit.
