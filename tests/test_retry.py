from .conftest import client, mock_payload
async def test_503_then_success(transport,no_sleep):
    out=await client(transport,no_sleep).request("http://test/mock-api/data",mock_payload(sequence="503,503,200"))
    assert (out["status"],out["attempts"],out["retries"]) == ("success",3,2)
    assert [x["backoff"] for x in out["logs"][:-1]] == [1,2]
async def test_exact_max_attempts(transport,no_sleep):
    out=await client(transport,no_sleep,retries=3).request("http://test/mock-api/data",mock_payload(sequence="503,503,503,503,200",run_id="max"))
    assert out["attempts"] == 4 and out["retries"] == 3 and out["status"] == "error"
