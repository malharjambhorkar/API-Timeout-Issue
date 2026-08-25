from .conftest import client, mock_payload
async def test_fallback_after_exhaustion(transport,no_sleep):
    fallback={"source":"cache"}
    out=await client(transport,no_sleep).request("http://test/mock-api/data",mock_payload(sequence="503,503,503,503",run_id="fallback"),fallback)
    assert out["status"] == "fallback" and out["fallback_used"] and out["response"] == fallback
