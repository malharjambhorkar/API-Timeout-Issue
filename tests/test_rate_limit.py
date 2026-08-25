from .conftest import client, mock_payload
async def test_retry_after_is_preferred(transport,no_sleep):
    out=await client(transport,no_sleep,initial=1,maximum=8).request("http://test/mock-api/data",mock_payload(sequence="429,200",retry_after=5,run_id="rate"))
    assert out["status"] == "success" and out["logs"][0]["backoff"] == 5
