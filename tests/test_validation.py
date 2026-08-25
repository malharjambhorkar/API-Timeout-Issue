import httpx
from app.main import app
async def test_invalid_configuration_rejected():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://test") as c:
        response=await c.post("/api/test",json={"url":"bad","timeout":0,"max_retries":-1})
    assert response.status_code == 422
