import uuid
from app.client.resilient_client import ResilientAPIClient
from app.models import TestRequest

async def execute_test(request: TestRequest) -> dict:
    client = ResilientAPIClient(request.timeout, request.max_retries, request.initial_backoff, request.max_backoff, request.jitter)
    payload = dict(request.payload)
    payload["__mock_settings"] = {**request.mock.model_dump(), "run_id": uuid.uuid4().hex}
    return await client.request(request.url, payload, request.fallback_data)
