from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.project import Project
from app.models.requirement import Requirement
from app.schemas.requirement import ApprovalResponse, ExtractionPayload, ExtractionResponse, RequirementRead
from app.services.ollama import OllamaError, extract_requirements

router = APIRouter(prefix="/api/v1/projects/{project_id}/requirements", tags=["requirements"])


def _get_project(project_id: str, db: Session) -> Project:
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    return project


@router.get("", response_model=list[RequirementRead])
def list_requirements(project_id: str, db: Session = Depends(get_db)):
    _get_project(project_id, db)
    return list(db.scalars(select(Requirement).where(Requirement.project_id == project_id).order_by(Requirement.requirement_key)).all())


@router.post("/extract", response_model=ExtractionResponse)
async def extract_project_requirements(project_id: str, payload: ExtractionPayload, db: Session = Depends(get_db)):
    project = _get_project(project_id, db)
    try:
        generated = await extract_requirements(project.name, project.description, payload.description)
    except OllamaError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    raw_items = generated.get("requirements")
    if not isinstance(raw_items, list) or not raw_items:
        raise HTTPException(status_code=502, detail="The AI response did not contain a non-empty requirements list.")
    validated = []
    for item in raw_items[:15]:
        try:
            from app.schemas.requirement import RequirementDraft
            validated.append(RequirementDraft.model_validate(item))
        except Exception as exc:
            raise HTTPException(status_code=502, detail="The AI returned a requirement that did not match the expected schema. Please retry.") from exc
    db.query(Requirement).filter(Requirement.project_id == project_id, Requirement.status == "draft").delete(synchronize_session=False)
    rows = []
    for index, item in enumerate(validated, start=1):
        row = Requirement(project_id=project_id, requirement_key=f"REQ-{index:03d}", type=item.type, description=item.description, priority=item.priority, status="draft", acceptance_criteria=item.acceptance_criteria)
        db.add(row)
        rows.append(row)
    project.status = "requirements_review"
    db.commit()
    for row in rows:
        db.refresh(row)
    return ExtractionResponse(
        project_id=project_id,
        requirements=[RequirementRead.model_validate(row) for row in rows],
        assumptions=generated.get("assumptions", []) if isinstance(generated.get("assumptions", []), list) else [],
        clarification_questions=generated.get("clarification_questions", []) if isinstance(generated.get("clarification_questions", []), list) else [],
    )


@router.post("/approve", response_model=ApprovalResponse)
def approve_requirements(project_id: str, db: Session = Depends(get_db)):
    project = _get_project(project_id, db)
    rows = list(db.scalars(select(Requirement).where(Requirement.project_id == project_id)).all())
    if not rows:
        raise HTTPException(status_code=400, detail="There are no requirements to approve.")
    for row in rows:
        row.status = "approved"
    project.status = "approved"
    db.commit()
    return ApprovalResponse(project_id=project_id, status="approved", approved_count=len(rows))
