from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class RequirementDraft(BaseModel):
    type: Literal["functional", "nonfunctional", "constraint"]
    description: str = Field(min_length=8, max_length=1500)
    priority: Literal["low", "medium", "high", "critical"] = "medium"
    acceptance_criteria: list[str] = Field(min_length=1, max_length=8)


class ExtractionPayload(BaseModel):
    description: str = Field(min_length=30, max_length=12000)


class ExtractionResponse(BaseModel):
    project_id: str
    requirements: list["RequirementRead"]
    assumptions: list[str]
    clarification_questions: list[str]


class RequirementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    requirement_key: str
    type: str
    description: str
    priority: str
    status: str
    acceptance_criteria: list[str]


class ApprovalResponse(BaseModel):
    project_id: str
    status: str
    approved_count: int
