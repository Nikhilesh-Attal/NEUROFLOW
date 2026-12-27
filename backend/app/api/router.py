from fastapi import APIRouter
from app.api.routes import health, planning, projects, requirements

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(projects.router)
api_router.include_router(requirements.router)
api_router.include_router(planning.router)
