import httpx, pytest
from app.main import app
from app.client.resilient_client import ResilientAPIClient

@pytest.fixture
def transport(): return httpx.ASGITransport(app=app)

@pytest.fixture
def no_sleep():
    async def sleep(_): pass
    return sleep

def client(transport, no_sleep, retries=3, timeout=.05, initial=1, maximum=8, jitter=False):
    return ResilientAPIClient(timeout, retries, initial, maximum, jitter, transport=transport, sleep=no_sleep)

def mock_payload(mode="sequence", sequence="200", **extra):
    return {"message":"hello", "__mock_settings":{"mode":mode,"sequence":sequence,"retry_after":2,"timeout_delay":.1,"run_id":extra.pop("run_id", "test-"+sequence), **extra}}
