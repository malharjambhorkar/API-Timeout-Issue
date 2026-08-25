from .conftest import client, mock_payload
async def test_success_one_attempt(transport,no_sleep):
    out=await client(transport,no_sleep).request("http://test/mock-api/data",mock_payload(sequence="200"))
    assert out["status"] == "success" and out["attempts"] == 1 and out["retries"] == 0
