# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on empty or malformed responses
If Gemini returns a response object but with empty text or missing usage_metadata fields, should this trigger a retry or be treated as a valid response?

**A)** Retry - treat it like a failure  
**B)** Accept it - return empty text and zero tokens where fields are missing  
**C)** Raise GeminiAPIError immediately without retry  
**D)** Other (please describe)

**Recommended: B** - The tests expect us to read what Gemini sends. If Gemini sends a response with empty text, that's a valid answer (even if unhelpful). Missing metadata is unexpected but shouldn't block the user.

[Answer]:B

---

## Question 2: What exceptions should trigger a retry?
Should we retry on all exceptions, or only specific ones (like network errors, 503 Service Unavailable, rate limits)?

**A)** Retry on any exception from generate_content()  
**B)** Retry only on specific error types (network, 503, 429 rate limit)  
**C)** Retry only if the exception message contains certain keywords  
**D)** Other (please describe)

**Recommended: A** - The test uses a generic RuntimeError. For reliability, we should retry any failure during the call itself, not try to parse error types.

[Answer]:A

---

## Question 3: Return value when Gemini response has no text
If the response object exists but response.text is None or empty string, what should the "reply" field contain?

**A)** Empty string ""  
**B)** None  
**C)** A fallback message like "(no response)"  
**D)** Other (please describe)

**Recommended: A** - The handler expects a string. An empty string is clean and the handler can decide how to present it.

[Answer]:A

---

## Question 4: Duration measurement across retries
Should the "duration" field include the time spent on failed attempts, or only the successful call?

**A)** Total time including all retries and waits  
**B)** Only the time of the successful call  
**C)** Other (please describe)

**Recommended: A** - The user cares about total latency. If retries took 5 seconds, that's the real cost to the employee waiting.

[Answer]:A

---

## Question 5: GeminiAPIError message content
When all 3 attempts fail, what should the GeminiAPIError message say?

**A)** A generic message: "Gemini API unavailable after 3 attempts"  
**B)** Include details from the last exception  
**C)** A very short message: "API unavailable"  
**D)** Other (please describe)

**Recommended: A** - The handler converts this to a friendly message, so we just need something clear for logs. Including exception details could leak internal info to the user.

[Answer]:A

---

## Question 6: Logging during retries
Should call_gemini() log each retry attempt, or stay silent and let tenacity handle logging?

**A)** Log each attempt with logger.warning or logger.info  
**B)** No logging - keep it clean, tenacity can log if configured  
**C)** Log only the final failure  
**D)** Other (please describe)

**Recommended: B** - The function already has a logger configured, but adding retry logs creates noise. The handler logs the successful result, and test output will be cleaner without intermediate attempt messages.

[Answer]:B

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The API key will always be present in .env during real use** - check.py validates this, so call_gemini() doesn't need to validate the key itself.

2. **The @traceable decorator reads usage_metadata from our return dict automatically** - the existing code structure and docstring confirm this pattern.

3. **Empty response text is rare but valid** - Gemini might return very short responses, and we should pass them through rather than treating them as errors.

4. **Tenacity's default behavior (retrying any exception) is acceptable** - we don't need to customize which exceptions trigger retries beyond the stop and wait configuration.

5. **The tests define the contract** - especially test_module1.py's FakeClient behavior shows exactly how to structure the call and return value.
