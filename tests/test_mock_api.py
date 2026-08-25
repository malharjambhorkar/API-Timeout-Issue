import httpx
from app.main import app
async def test_mock_sequence_is_deterministic():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        settings={"mode":"sequence","sequence":"503,200","run_id":"mock-deterministic"}
        assert (await c.post("/mock-api/data",json={"__mock_settings":settings})).status_code == 503
        assert (await c.post("/mock-api/data",json={"__mock_settings":settings})).status_code == 200
