from fastapi import APIRouter, HTTPException
from app.models import TestRequest
from app.services.request_service import execute_test
router = APIRouter(prefix="/api")
@router.post("/test")
async def test_api(request: TestRequest):
    try: return await execute_test(request)
    except Exception as exc:
        raise HTTPException(400, detail="Unable to complete API test. Check the URL and configuration.") from exc
