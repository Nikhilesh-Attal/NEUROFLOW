from uuid import uuid4
import httpx
from pydantic import ValidationError
from app.core.config import settings
from app.schemas.planning import ArchitecturePlanData
from app.services.ollama import OllamaError, _extract_json


def _validate_requirement_links(plan: ArchitecturePlanData, valid_keys: set[str]) -> None:
    for item in plan.file_structure:
        unknown = set(item.requirement_keys) - valid_keys
        if unknown:
            raise OllamaError(f"Architecture plan references unknown requirements: {', '.join(sorted(unknown))}")
    for task in plan.implementation_tasks:
        unknown = set(task.requirement_keys) - valid_keys
        if unknown:
            raise OllamaError(f"Task {task.task_id} references unknown requirements: {', '.join(sorted(unknown))}")
        unknown_dependencies = set(task.dependencies) - {
            other.task_id for other in plan.implementation_tasks
        }
        if unknown_dependencies:
            raise OllamaError(f"Task {task.task_id} has unknown task dependencies.")


async def generate_architecture_plan(project, requirements) -> ArchitecturePlanData:
    valid_keys = {item.requirement_key for item in requirements}
    requirement_payload = [
        {
            "requirement_key": item.requirement_key,
            "type": item.type,
            "description": item.description,
            "priority": item.priority,
            "acceptance_criteria": item.acceptance_criteria,
        }
        for item in requirements
    ]
    prompt = f"""You are a pragmatic software architect. Produce a buildable architecture and an ordered implementation plan.
Return ONLY a JSON object matching this schema:
{{
  "summary": "architecture summary",
  "architecture_style": "for example modular monolith",
  "components": [{{"name":"...", "responsibility":"...", "technology":"..."}}],
  "data_models": [{{"name":"...", "purpose":"...", "fields":["..."]}}],
  "api_endpoints": [{{"method":"GET|POST|PUT|PATCH|DELETE", "path":"/...", "purpose":"..."}}],
  "file_structure": [{{"path":"relative/path", "purpose":"...", "requirement_keys":["REQ-001"]}}],
  "implementation_tasks": [{{"task_id":"TASK-001", "title":"...", "description":"...", "order":1, "requirement_keys":["REQ-001"], "files":["relative/path"], "dependencies":[]}}]
}}
Rules:
- Use only requirement IDs supplied below. Never invent IDs.
- Every implementation task must link to one or more supplied requirement IDs.
- Keep the solution appropriate for a small, maintainable MVP.
- Prefer a modular monolith over microservices unless requirements justify otherwise.
- Include practical files and concrete implementation tasks in dependency order.
- Use the target stack when supplied. Do not silently replace a requested technology.
- Do not claim an external service is configured. State assumptions in the summary if needed.
- Return valid JSON only. No markdown fences.

PROJECT:
Name: {project.name}
Description: {project.description}
Target stack: {project.target_stack}

APPROVED REQUIREMENTS:
{requirement_payload}
"""
    url = f"{settings.ollama_base_url.rstrip('/')}/api/generate"
    try:
        async with httpx.AsyncClient(timeout=settings.ollama_timeout_seconds) as client:
            response = await client.post(
                url,
                json={
                    "model": settings.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                    "options": {"temperature": 0.15},
                },
            )
            response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise OllamaError("Ollama timed out while creating the architecture plan.") from exc
    except httpx.HTTPError as exc:
        raise OllamaError(
            "Could not reach Ollama. Check that it is running and the configured model is installed."
        ) from exc

    payload = response.json()
    raw = payload.get("response")
    if not isinstance(raw, str) or not raw.strip():
        raise OllamaError("Ollama returned an empty architecture plan.")
    try:
        plan = ArchitecturePlanData.model_validate(_extract_json(raw))
    except (ValidationError, OllamaError) as exc:
        raise OllamaError(f"The generated architecture plan failed validation: {exc}") from exc

    _validate_requirement_links(plan, valid_keys)
    return plan
