from typing import Any, Literal
from pydantic import BaseModel, Field, field_validator
from .config import MAX_BACKOFF_SECONDS, MAX_RETRIES, MAX_TIMEOUT_SECONDS

FailureMode = Literal["success", "400", "401", "403", "404", "422", "500", "502", "503", "504", "429", "timeout", "random", "sequence"]

class MockSettings(BaseModel):
    mode: FailureMode = "success"
    sequence: str = ""
    random_failure_rate: int = Field(70, ge=0, le=100)
    timeout_delay: float = Field(3, ge=0, le=30)
    retry_after: float = Field(1, ge=0, le=30)
    random_seed: int | None = None

    @field_validator("sequence")
    @classmethod
    def valid_sequence(cls, value: str) -> str:
        if not value.strip(): return value
        allowed = {"200", "400", "401", "403", "404", "422", "429", "500", "502", "503", "504", "timeout"}
        if any(x.strip().lower() not in allowed for x in value.split(",")):
            raise ValueError("sequence accepts comma-separated HTTP codes or timeout")
        return value

class TestRequest(BaseModel):
    url: str = Field(min_length=8, max_length=2048)
    method: Literal["POST"] = "POST"
    payload: dict[str, Any] = Field(default_factory=dict)
    timeout: float = Field(2, gt=0, le=MAX_TIMEOUT_SECONDS)
    max_retries: int = Field(3, ge=0, le=MAX_RETRIES)
    initial_backoff: float = Field(0.2, ge=0, le=MAX_BACKOFF_SECONDS)
    max_backoff: float = Field(2, gt=0, le=MAX_BACKOFF_SECONDS)
    jitter: bool = False
    fallback_data: dict[str, Any] | None = None
    mock: MockSettings = Field(default_factory=MockSettings)

    @field_validator("url")
    @classmethod
    def valid_url(cls, value: str) -> str:
        if not value.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        return value

class AttemptLog(BaseModel):
    timestamp: str
    request_id: str
    attempt: int
    max_attempts: int
    status: int | None = None
    error_type: str | None = None
    retryable: bool
    action: str
    backoff: float | None = None
    elapsed: float
    message: str
