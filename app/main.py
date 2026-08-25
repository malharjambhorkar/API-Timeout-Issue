from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.mock_api.flaky_api import router as mock_router
from app.routes.api import router as api_router
from app.routes.health import router as health_router

app = FastAPI(title="API Timeout & Resilience Tester")
app.include_router(health_router); app.include_router(api_router); app.include_router(mock_router)
app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="static")
