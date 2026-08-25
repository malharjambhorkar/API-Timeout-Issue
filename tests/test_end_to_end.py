from .conftest import client, mock_payload
async def test_mixed_retry_sequence(transport,no_sleep):
    out=await client(transport,no_sleep).request("http://test/mock-api/data",mock_payload(sequence="503,429,500,200",retry_after=2,run_id="mixed"))
    assert out["status"] == "success" and out["attempts"] == 4 and out["retries"] == 3
