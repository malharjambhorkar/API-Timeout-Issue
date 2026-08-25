# API Timeout & Resilience Tester

A local, production-style demonstration tool that makes transient API failures visible and understandable. Configure a request, deliberately reproduce failures, and inspect each timeout, retry decision, backoff period, final result, and fallback response.

![API Timeout & Resilience Tester dashboard](images/resilience-tester-dashboard.png)

*Dashboard showing the request configuration, scenario controls, final result, and per-attempt resilience logs.*

## Features

- Configurable target API URL, JSON payload, timeout, retry count, initial/max backoff, jitter, and fallback JSON.
- Intentionally unreliable mock endpoint at `POST /mock-api/data`.
- Deterministic failure modes: success, 400, 401, 403, 404, 422, 429, 500, 502, 503, 504, and timeout.
- Sequence mode for repeatable demonstrations, for example `503,503,200` and `429,500,503,200`.
- Seedable random failure mode for reproducible tests.
- Real asynchronous `httpx` timeout handling; requests cannot hang indefinitely.
- Explicit retry classification: retries 429, 500, 502, 503, 504, timeout, and network errors; stops immediately for non-retryable 4xx failures.
- Bounded exponential backoff using `initial_backoff × 2^(retry_number - 1)`.
- Optional ±20% jitter, which can be disabled for deterministic behavior.
- `Retry-After` support: numeric 429 headers take precedence over normal backoff and remain capped by the configured maximum.
- Fallback responses returned only after retryable attempts are exhausted.
- Unique request ID shared by all attempts in one operation.
- Structured server logs and UI attempt logs containing status/error, retryability, action, elapsed time, and backoff duration.
- Final result summary: status, attempts, retries used, duration, HTTP status, fallback use, and response body.
- Predefined UI scenarios for success, retry then success, rate limit, timeout, retries exhausted, fallback, and immediate non-retryable failure.
- Responsive, accessible vanilla HTML/CSS/JavaScript frontend with semantic labels, visible focus states, keyboard-accessible controls, and live status regions.
- Request validation for URL format, timeout range, retry range, backoff range, mock settings, and JSON input.
- FastAPI health endpoint, Dockerfile, single-command startup script, and automated pytest suite.

## Architecture

```text
Web UI → FastAPI /api/test → Request service → ResilientAPIClient → Flaky /mock-api/data
                                      │                │
                                      └── logs/result ← timeout · retry · backoff · fallback
```

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open [http://localhost:8000](http://localhost:8000). Run automated tests with:

```bash
pytest -v
```

## Demonstration scenarios

| Scenario | Expected behavior |
| --- | --- |
| `200` | One attempt; success; no retry. |
| `503,200` | Retry after backoff, then success on attempt 2. |
| `429,200` | Uses `Retry-After`, then succeeds. |
| `timeout,200` | Detects a timeout, retries, then succeeds. |
| `503,503,503,503` | Four total attempts when `max_retries=3`; retries are exhausted. |
| Persistent 503 + fallback | Returns configured fallback after exhaustion. |
| `400` | One request only; no retry; final error. |

`max_retries=3` means one initial attempt plus three retry attempts: a maximum of four HTTP requests.

## Endpoints

- `GET /health` returns `{"status":"healthy"}`.
- `POST /mock-api/data` is the intentionally flaky external-service simulator.
- `POST /api/test` executes a resilient request and returns final status, attempts, retries, duration, final HTTP status, request ID, logs, and response or fallback data.

## Safety and troubleshooting

The API validates URLs and configuration values, limits timeouts to 30 seconds and retries to 8, and avoids logging payload contents. This is a local debugging tool; do not aim it at sensitive or untrusted services. If port 8000 is occupied, stop the process using it or run Uvicorn on another port. Connection-refused and DNS failures are classified as retryable network errors.
