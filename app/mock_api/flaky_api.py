import asyncio, random
from fastapi import APIRouter, Response
from app.models import MockSettings

router = APIRouter()
_sequence_positions: dict[str, int] = {}

def choose_outcome(settings: MockSettings, key: str) -> str:
    if settings.mode == "sequence":
        sequence = [x.strip().lower() for x in settings.sequence.split(",") if x.strip()] or ["200"]
        position = _sequence_positions.get(key, 0)
        _sequence_positions[key] = position + 1
        return sequence[min(position, len(sequence)-1)]
    if settings.mode == "random":
        rng = random.Random((settings.random_seed or 0) + _sequence_positions.get(key, 0))
        _sequence_positions[key] = _sequence_positions.get(key, 0) + 1
        return "503" if rng.randrange(100) < settings.random_failure_rate else "200"
    return "200" if settings.mode == "success" else settings.mode

@router.post("/mock-api/data")
async def mock_data(payload: dict, response: Response):
    raw = payload.pop("__mock_settings", {})
    settings = MockSettings.model_validate(raw)
    key = raw.get("run_id", "default")
    outcome = choose_outcome(settings, key)
    if outcome == "timeout":
        await asyncio.sleep(settings.timeout_delay)
        return {"status": "success", "message": "Delayed request completed", "received_payload": payload}
    status = int(outcome)
    if status == 200:
        return {"status": "success", "message": "Request processed successfully", "received_payload": payload}
    if status == 429:
        response.headers["Retry-After"] = str(settings.retry_after)
    response.status_code = status
    return {"status": "error", "message": f"Mock failure HTTP {status}", "received_payload": payload}
