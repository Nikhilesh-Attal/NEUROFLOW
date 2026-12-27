import json
import re
import httpx
from app.core.config import settings


class OllamaError(RuntimeError):
    pass


def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    cleaned = re.sub(r"^\`\`\`(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*\`\`\`$", "", cleaned)
    try:
        value = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            raise OllamaError("The local model did not return valid JSON.")
        try:
            value = json.loads(match.group(0))
        except json.JSONDecodeError as exc:
            raise OllamaError("The local model returned malformed JSON.") from exc
    if not isinstance(value, dict):
        raise OllamaError("The local model response must be a JSON object.")
    return value


async def extract_requirements(project_name: str, project_description: str, user_brief: str) -> dict:
    prompt = f"""You are a software requirements analyst. Analyse the project brief and return ONLY a JSON object.
Schema:
{{
  "requirements": [
    {{
      "type": "functional|nonfunctional|constraint",
      "description": "one clear, testable requirement",
      "priority": "low|medium|high|critical",
      "acceptance_criteria": ["observable pass condition"]
    }}
  ],
  "assumptions": ["explicit assumption, if any"],
  "clarification_questions": ["important unanswered question, if any"]
}}
Rules:
- Produce 3 to 15 distinct requirements.
- Every requirement must have 1 to 5 concrete acceptance criteria.
- Do not invent business facts. Put uncertain details in assumptions or clarification_questions.
- Keep descriptions actionable and testable.
- Return no markdown fences or commentary.

Project: {project_name}
Project description: {project_description}
Current brief: {user_brief}
"""
    url = f"{settings.ollama_base_url.rstrip('/')}/api/generate"
    try:
        async with httpx.AsyncClient(timeout=settings.ollama_timeout_seconds) as client:
            response = await client.post(url, json={
                "model": settings.ollama_model,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {"temperature": 0.2},
            })
            response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise OllamaError("Ollama timed out. Try again or increase OLLAMA_TIMEOUT_SECONDS.") from exc
    except httpx.HTTPError as exc:
        raise OllamaError(f"Could not call Ollama at {url}. Check that Ollama is running and the model is installed.") from exc
    payload = response.json()
    raw = payload.get("response")
    if not isinstance(raw, str) or not raw.strip():
        raise OllamaError("Ollama returned an empty response.")
    return _extract_json(raw)
