import httpx
from app.config import RETRYABLE_STATUS_CODES

def is_retryable_status(status_code: int) -> bool:
    return status_code in RETRYABLE_STATUS_CODES

def is_retryable_exception(exc: Exception) -> bool:
    return isinstance(exc, (httpx.TimeoutException, httpx.NetworkError))
