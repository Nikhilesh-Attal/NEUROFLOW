import pytest
from pydantic import ValidationError
from app.schemas.planning import ArchitecturePlanData, ImplementationTask
from app.services.planner import _validate_requirement_links
from app.services.ollama import OllamaError


def valid_plan_payload():
    return {
        "summary": "A modular application with a small API and persistent project data.",
        "architecture_style": "modular monolith",
        "components": [{
            "name": "API",
            "responsibility": "Expose project operations and coordinate business services.",
            "technology": "FastAPI",
        }],
        "data_models": [{
            "name": "Project",
            "purpose": "Stores the user-created project workspace.",
            "fields": ["id", "name"],
        }],
        "api_endpoints": [{
            "method": "POST",
            "path": "/api/projects",
            "purpose": "Create a new project workspace.",
        }],
        "file_structure": [{
            "path": "app/main.py",
            "purpose": "Creates and configures the API application.",
            "requirement_keys": ["REQ-001"],
        }],
        "implementation_tasks": [{
            "task_id": "TASK-001",
            "title": "Create project API",
            "description": "Implement the project creation endpoint and persistence.",
            "order": 1,
            "requirement_keys": ["REQ-001"],
            "files": ["app/main.py"],
            "dependencies": [],
        }],
    }


def test_architecture_plan_schema_accepts_valid_payload():
    plan = ArchitecturePlanData.model_validate(valid_plan_payload())
    assert plan.implementation_tasks[0].task_id == "TASK-001"


def test_duplicate_task_ids_are_rejected():
    payload = valid_plan_payload()
    payload["implementation_tasks"].append(payload["implementation_tasks"][0])
    with pytest.raises(ValidationError):
        ArchitecturePlanData.model_validate(payload)


def test_unknown_requirement_reference_is_rejected():
    plan = ArchitecturePlanData.model_validate(valid_plan_payload())
    with pytest.raises(OllamaError, match="unknown requirements"):
        _validate_requirement_links(plan, {"REQ-002"})


def test_unknown_task_dependency_is_rejected():
    payload = valid_plan_payload()
    payload["implementation_tasks"][0]["dependencies"] = ["TASK-999"]
    plan = ArchitecturePlanData.model_validate(payload)
    with pytest.raises(OllamaError, match="unknown task dependencies"):
        _validate_requirement_links(plan, {"REQ-001"})
