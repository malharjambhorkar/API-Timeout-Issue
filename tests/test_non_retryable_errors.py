import pytest
from .conftest import client, mock_payload
@pytest.mark.parametrize("code",["400","401","403","404","422"])
async def test_non_retryable_stops_immediately(transport,no_sleep,code):
    out=await client(transport,no_sleep).request("http://test/mock-api/data",mock_payload(sequence=code,run_id="non"+code))
    assert out["status"] == "error" and out["attempts"] == 1 and out["retries"] == 0
