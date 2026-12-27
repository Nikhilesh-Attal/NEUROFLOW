from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.architecture_plan import ArchitecturePlan
from app.models.project import Project
from app.models.requirement import Requirement
from app.schemas.planning import ArchitecturePlanGenerateResponse, ArchitecturePlanRead
from app.services.ollama import OllamaError
from app.services.planner import generate_architecture_plan

router = APIRouter(prefix="/api/v1/projects/{project_id}/planning", tags=["planning"])


def _load_project_and_requirements(project_id: str, db: Session):
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")
    requirements = list(
        db.scalars(
            select(Requirement)
            .where(Requirement.project_id == project_id)
            .order_by(Requirement.requirement_key)
        ).all()
    )
    if not requirements:
        raise HTTPException(status_code=400, detail="Approve project requirements before generating an architecture plan.")
    if any(item.status != "approved" for item in requirements):
        raise HTTPException(status_code=409, detail="All requirements must be approved before planning.")
    return project, requirements


@router.post("/generate", response_model=ArchitecturePlanGenerateResponse)
async def generate_plan(project_id: str, db: Session = Depends(get_db)):
    project, requirements = _load_project_and_requirements(project_id, db)
    try:
        plan = await generate_architecture_plan(project, requirements)
    except OllamaError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    existing = db.scalar(
        select(ArchitecturePlan).where(ArchitecturePlan.project_id == project_id)
    )
    if existing:
        existing.plan = plan.model_dump(mode="json")
    else:
        existing = ArchitecturePlan(
            id=str(uuid4()),
            project_id=project_id,
            plan=plan.model_dump(mode="json"),
        )
        db.add(existing)
    project.status = "architecture_ready"
    db.commit()
    return ArchitecturePlanGenerateResponse(
        project_id=project_id,
        status=project.status,
        plan=plan,
    )


@router.get("", response_model=ArchitecturePlanRead)
def get_plan(project_id: str, db: Session = Depends(get_db)):
    _load_project_and_requirements(project_id, db)
    record = db.scalar(
        select(ArchitecturePlan).where(ArchitecturePlan.project_id == project_id)
    )
    if record is None:
        raise HTTPException(status_code=404, detail="Architecture plan has not been generated.")
    return record
