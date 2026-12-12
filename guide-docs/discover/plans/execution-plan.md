# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. gemini_client.py (modify)
**What:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Why:** This is the only missing piece. The function signature, imports, MODEL_NAME, GeminiAPIError class, and @traceable decorator are already in place.

**Changes:**
- Add retry decorator with tenacity's `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- Implement the function body:
  - Start a timer to measure total duration
  - Create genai.Client with API key from environment
  - Call client.models.generate_content() with model, contents, and config
  - Extract text from response (handle empty text as "")
  - Extract token counts from response.usage_metadata
  - Calculate duration
  - Return dict with reply, usage_metadata, and duration
  - If all retries fail, tenacity will raise the last exception; catch it and raise GeminiAPIError

**Lines affected:** Approximately 20-30 lines inside the function body (currently just raises NotImplementedError).

## Files Not Changing

The following files are given and work correctly:
- `handler.py` - already calls call_gemini and handles GeminiAPIError
- `main.py` - FastAPI server routes
- `ask.py` - CLI tool for testing
- `check.py` - validation script
- `ui/` - frontend chat interface
- `tests/test_module1.py` - locked test file (we won't modify it)
- `pyproject.toml` - dependencies are correct
- `.env` - contains keys (not in git)

## Tests to Run

### 1. Unit tests
**Command:** `uv run pytest tests/test_module1.py`

**Expected:** All 7 tests pass (the live test is skipped by default):
- test_it_returns_the_answer
- test_it_returns_the_real_token_counts
- test_it_sends_the_question_and_the_instruction
- test_it_reports_how_long_the_call_took
- test_a_failure_is_retried
- test_it_gives_up_after_three_attempts
- test_live_gemini_answers (skipped unless RUN_LIVE=1)

### 2. CLI integration test
**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Expected:** JSON response with:
- A reply string with actual content from Gemini
- Usage section showing input_tokens, output_tokens, total_tokens all > 0
- Steps showing the AI call succeeded

### 3. Full system check
**Command:** `uv run check.py`

**Expected:** All 7 checks PASS:
- Environment Settings
- Chat Page (GET /)
- Employees Endpoint (GET /api/employees)
- Chat Endpoint (POST /api/chat)
- Gemini API
- LangSmith Tracing
- Handler Function

### 4. Chat page route test
**Tool:** FastAPI TestClient in check.py already does this

**Expected:** POST /api/chat returns reply, steps, and usage with real token counts

## What We Will Not Do

- **Not changing the function signature** - the parameters and decorator stay as given
- **Not adding new dependencies** - google-genai, tenacity, langsmith are already installed
- **Not creating extra error classes** - GeminiAPIError already exists
- **Not adding configuration** - MODEL_NAME and retry parameters are hardcoded as specified
- **Not handling image input** - handler.py already rejects images; we only process text
- **Not implementing conversation history** - Module 1 sends only the current message; history comes in Module 3
- **Not adding logging inside call_gemini** - the logger is configured but we'll keep the function clean; handler.py logs the results

## Work Estimate

This is one small unit of work:
- One function body to implement (~25 lines)
- Clear specification from the docstring and tests
- All infrastructure already in place
- Estimated time: Implementation 15-20 minutes, testing and verification 10 minutes
