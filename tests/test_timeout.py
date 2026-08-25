import httpx
from app.client.resilient_client import ResilientAPIClient

async def test_timeout_retries_then_success(no_sleep):
    attempts = 0
    async def handler(request):
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise httpx.ReadTimeout("simulated timeout", request=request)
        return httpx.Response(200, json={"status": "success"}, request=request)
    client = ResilientAPIClient(.01, 3, 1, 8, False, transport=httpx.MockTransport(handler), sleep=no_sleep)
    out = await client.request("http://test/data", {"message": "hello"})
    assert out["status"] == "success" and out["attempts"] == 2
