# API Timeout & Resilience Tester — Implementation Prompt

## Objective

Build a complete, production-style local demonstration project called **API Timeout & Resilience Tester**. Its purpose is to reproduce intermittent external API failures and clearly demonstrate how a resilient asynchronous API client handles them without crashing.

The finished application must be runnable locally, not merely a scaffold. It must make every attempt, error, retry decision, wait, final success/failure, and fallback outcome observable.

## Required stack

- Python 3.11+
- FastAPI and Uvicorn
- Pydantic and httpx
- HTML, CSS, and vanilla JavaScript frontend
- pytest, pytest-asyncio, and httpx test client
- Standard-library structured logging

Use manual retry logic instead of hiding the behavior behind a retry library. Use async I/O and `await asyncio.sleep(...)`; never block the FastAPI event loop with `time.sleep(...)`.

## Suggested project structure

```text
api-timeout-resilience/
├── app/
│   ├── client/          # resilient client, retry policy, backoff
│   ├── mock_api/        # intentionally flaky endpoint
│   ├── routes/          # API and health routes
│   ├── services/        # request orchestration
│   ├── static/          # HTML, CSS, JavaScript
│   ├── config.py
│   ├── logging_config.py
│   ├── main.py
│   └── models.py
├── tests/
├── README.md
├── requirements.txt
├── pytest.ini
├── run.py
└── Dockerfile
```

## Architecture

```text
Web UI (configuration + logs)
          ↓
FastAPI backend / request service
          ↓
Resilient API client
  timeout · retry policy · backoff · jitter · fallback
          ↓
Flaky mock API
  200 · 429 · 500 · 502 · 503 · 504 · timeout
```

## Functional requirements

### Configurable request

Provide fields for API URL, HTTP method, JSON payload, timeout, maximum retries, initial backoff, maximum backoff, jitter, and optional fallback JSON. Validate malformed JSON, invalid URLs, zero/negative timeouts, negative/excessive retries, and invalid fallback data. Apply reasonable body, timeout, retry, and backoff limits. Never expose raw stack traces to normal users or log sensitive payload data by default.

### Flaky mock API

Implement `POST /mock-api/data`, accepting JSON and returning a received-payload success response on `200`. It must deterministically simulate `500`, `502`, `503`, `504`, `429` (with a numeric `Retry-After` header), timeout/delay, random failure rate, and a sequence mode.

Sequence examples:

```text
503,503,200        # retry twice, then success
429,500,503,200    # mixed transient failures
503,503,503,503    # retry exhaustion
```

Random behavior must support a controllable seed for reproducible tests.

### Resilient client

Create a reusable `ResilientAPIClient` with configuration similar to:

```python
ResilientAPIClient(
    timeout=2,
    max_retries=3,
    initial_backoff=1,
    max_backoff=30,
    jitter=True,
)
```

Expose an async request method accepting URL, payload, and optional fallback data. A value of `max_retries=3` means one initial attempt plus three retry attempts—a maximum of four total requests.

Retry only transient failures: HTTP 429, 500, 502, 503, 504, timeouts, connection failures, and temporary network errors. Do not retry 400, 401, 403, 404, 405, or 422 by default. Keep retry classification in dedicated functions such as `is_retryable_status` and `is_retryable_exception`.

Use exponential backoff:

```text
delay = initial_backoff × 2^(retry_number - 1)
```

Cap it at `max_backoff`, optionally apply ±20% jitter, and keep jitter disableable for deterministic tests. For 429, prefer the numeric `Retry-After` value over normal backoff while still applying a reasonable cap.

If retries are exhausted and fallback JSON is configured, return a result with status `fallback`; otherwise return a safe, meaningful `error` result. External failure must never crash the application.

### Observability

Generate one unique request ID per user operation and retain it for all attempts. Emit structured, readable log events that include timestamp, request ID, attempt/max attempts, URL/method, HTTP status or error type, retryability, action, backoff duration, elapsed time, and final outcome.

The UI must clearly distinguish `SUCCESS`, `RETRY`, `TIMEOUT`, `ERROR`, and `FALLBACK` using text as well as color. After each request it must show final status, total attempts, retries used, total duration, final HTTP status, fallback usage, and JSON response. Support clear/reset controls and a clean cancellation experience if cancellation is offered.

### Web UI

Build a polished, responsive UI for desktop, tablet, and mobile. Use cards/panels, readable typography, sensible spacing, monospace JSON/log views, empty/loading/error/success states, semantic labels, keyboard accessibility, visible focus indicators, sufficient contrast, and `aria-live` status/log regions.

Include predefined scenario controls for:

| Scenario | Expected result |
| --- | --- |
| `200` | Attempt 1 succeeds; no retry. |
| `503,200` | Retry once, then succeed. |
| `429,200` | Read `Retry-After`, wait, then succeed. |
| `timeout,200` | Detect timeout, retry, then succeed. |
| `503,503,503,503` | Four attempts with `max_retries=3`, then exhaustion. |
| persistent 503 + fallback | Exhaust retries, then return fallback. |
| `400` | One attempt, no retry, final error. |

The UI must make failures explicit—never reduce an error to only “Request failed.” For example, display the attempt number, HTTP status/error, retryability, retry action, and backoff duration.

## HTTP API

Implement at minimum:

```text
GET /health
POST /api/test
POST /mock-api/data
```

`GET /health` returns `{"status":"healthy"}`. `POST /api/test` receives request/retry/fallback configuration and returns final status, attempts, retries, duration, fallback usage, final status code, response data, request ID, and attempt logs.

## Testing and validation

Create readable behavioral tests—not only startup tests. Cover:

- 200 success: one attempt, zero retries, no fallback.
- 500→200 and 503→503→200 success flows.
- 429→200 with `Retry-After` respected.
- timeout→200 with retry performed.
- exactly four total attempts for four persistent 503 outcomes and `max_retries=3`.
- fallback after persistent retryable failure; safe error without fallback.
- 400, 401, 403, 404, and 422 stopping after one request.
- exponential delay values 1, 2, 4, 8; maximum backoff cap; jitter range; deterministic no-jitter behavior.
- invalid configuration and JSON validation.
- end-to-end paths for mixed failure sequences, fallback, and immediate non-retryable failure.

Mock the sleep/timing mechanism in tests so the test suite stays fast and deterministic. Before completion, run `pytest -v`, launch the application through `python run.py`, check the UI, inspect browser/backend errors, and verify retry counts manually.

## Documentation and delivery

Create a detailed README explaining the problem, architecture, feature list, setup for Windows/macOS/Linux, `python run.py`, `pytest`, endpoints, examples, retryable vs non-retryable errors, backoff, jitter, `Retry-After`, timeout handling, fallback, predefined scenarios, and troubleshooting.

The final handoff must list modified files, implemented features, test command and passing count, startup instructions, and any genuine limitations.
