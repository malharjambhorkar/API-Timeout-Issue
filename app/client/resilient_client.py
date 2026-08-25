import asyncio, time, uuid
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable
import httpx
from app.client.backoff import backoff_delay
from app.client.retry_policy import is_retryable_exception, is_retryable_status
from app.logging_config import logger

Sleep = Callable[[float], Awaitable[None]]

class ResilientAPIClient:
    def __init__(self, timeout: float, max_retries: int, initial_backoff: float, max_backoff: float, jitter: bool, *, transport: httpx.AsyncBaseTransport | None = None, sleep: Sleep = asyncio.sleep):
        self.timeout, self.max_retries = timeout, max_retries
        self.initial_backoff, self.max_backoff, self.jitter = initial_backoff, max_backoff, jitter
        self.transport, self.sleep = transport, sleep

    async def request(self, url: str, payload: dict[str, Any], fallback_data: dict[str, Any] | None = None) -> dict[str, Any]:
        request_id, started, attempts, logs = uuid.uuid4().hex[:12], time.perf_counter(), 0, []
        max_attempts = self.max_retries + 1
        async with httpx.AsyncClient(timeout=httpx.Timeout(self.timeout), transport=self.transport) as client:
            for attempt in range(1, max_attempts + 1):
                attempts = attempt; response = None; status = None; error = None
                try:
                    response = await client.post(url, json=payload)
                    status = response.status_code
                    if 200 <= status < 300:
                        self._log(logs, request_id, attempt, max_attempts, status, None, False, "success", None, started, "Request succeeded")
                        return self._result("success", attempts, started, False, response.json(), logs, request_id, status)
                    retryable = is_retryable_status(status)
                except Exception as exc:
                    if not is_retryable_exception(exc):
                        logger.exception("Unexpected client exception request_id=%s", request_id)
                    error, retryable = type(exc).__name__, is_retryable_exception(exc)
                can_retry = retryable and attempt < max_attempts
                delay = None
                if can_retry:
                    delay = backoff_delay(attempt, self.initial_backoff, self.max_backoff, self.jitter)
                    if status == 429 and response is not None:
                        try: delay = min(float(response.headers.get("Retry-After", delay)), self.max_backoff)
                        except ValueError: pass
                if can_retry:
                    message = f"Retrying in {delay:.2f}s"
                    self._log(logs, request_id, attempt, max_attempts, status, error, True, "retry", delay, started, message)
                    await self.sleep(delay)
                    continue
                message = "Retries exhausted" if retryable else "Not retryable"
                self._log(logs, request_id, attempt, max_attempts, status, error, retryable, "fallback" if fallback_data is not None else "error", None, started, message)
                if fallback_data is not None:
                    return self._result("fallback", attempts, started, True, fallback_data, logs, request_id, status, message)
                return self._result("error", attempts, started, False, None, logs, request_id, status, "API request failed after maximum retries" if retryable else f"Non-retryable failure ({status or error})")

    def _log(self, logs, request_id, attempt, max_attempts, status, error, retryable, action, delay, started, message):
        item = {"timestamp": datetime.now(timezone.utc).isoformat(), "request_id": request_id, "attempt": attempt, "max_attempts": max_attempts, "status": status, "error_type": error, "retryable": retryable, "action": action, "backoff": delay, "elapsed": round(time.perf_counter()-started, 4), "message": message}
        logs.append(item); logger.info("request_id=%s attempt=%s/%s status=%s error=%s retryable=%s action=%s backoff=%s", request_id, attempt, max_attempts, status, error, retryable, action, delay)

    def _result(self, status, attempts, started, fallback, response, logs, request_id, http_status, message=None):
        return {"status": status, "attempts": attempts, "retries": attempts-1, "duration": round(time.perf_counter()-started, 4), "fallback_used": fallback, "response": response, "logs": logs, "request_id": request_id, "final_http_status": http_status, "message": message}
