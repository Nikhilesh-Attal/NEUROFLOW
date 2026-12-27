import httpx
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    return {"service": settings.app_name, "status": "ok"}


@router.get("/health/db")
def database_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"database": "ok", "status": "ok"}
    except Exception:
        return {"database": "unavailable", "status": "error"}


@router.get("/health/ai")
async def ai_health():
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            response = await client.get(f"{settings.ollama_base_url.rstrip('/')}/api/tags")
            response.raise_for_status()
            models = response.json().get("models", [])
        names = [item.get("name", "") for item in models if isinstance(item, dict)]
        return {"ollama": "ok", "status": "ok", "models": names, "configured_model": settings.ollama_model}
    except Exception:
        return {"ollama": "unavailable", "status": "error", "models": [], "configured_model": settings.ollama_model}
