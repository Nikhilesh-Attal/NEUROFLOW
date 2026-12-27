from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ArchitectureComponent(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    responsibility: str = Field(min_length=10, max_length=1000)
    technology: str = Field(min_length=2, max_length=120)


class DataModelPlan(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    purpose: str = Field(min_length=8, max_length=500)
    fields: list[str] = Field(min_length=1, max_length=30)


class ApiEndpointPlan(BaseModel):
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"]
    path: str = Field(min_length=2, max_length=200)
    purpose: str = Field(min_length=8, max_length=500)


class FilePlan(BaseModel):
    path: str = Field(min_length=3, max_length=240)
    purpose: str = Field(min_length=8, max_length=500)
    requirement_keys: list[str] = Field(default_factory=list, max_length=30)


class ImplementationTask(BaseModel):
    task_id: str = Field(min_length=3, max_length=30)
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(min_length=10, max_length=1200)
    order: int = Field(ge=1, le=200)
    requirement_keys: list[str] = Field(min_length=1, max_length=30)
    files: list[str] = Field(default_factory=list, max_length=30)
    dependencies: list[str] = Field(default_factory=list, max_length=30)


class ArchitecturePlanData(BaseModel):
    summary: str = Field(min_length=20, max_length=2000)
    architecture_style: str = Field(min_length=3, max_length=120)
    components: list[ArchitectureComponent] = Field(min_length=1, max_length=20)
    data_models: list[DataModelPlan] = Field(default_factory=list, max_length=30)
    api_endpoints: list[ApiEndpointPlan] = Field(default_factory=list, max_length=80)
    file_structure: list[FilePlan] = Field(min_length=1, max_length=100)
    implementation_tasks: list[ImplementationTask] = Field(min_length=1, max_length=100)

    @field_validator("implementation_tasks")
    @classmethod
    def task_ids_must_be_unique(cls, tasks):
        ids = [task.task_id for task in tasks]
        if len(ids) != len(set(ids)):
            raise ValueError("Implementation task IDs must be unique.")
        return tasks


class ArchitecturePlanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    plan: ArchitecturePlanData
    created_at: datetime
    updated_at: datetime


class ArchitecturePlanGenerateResponse(BaseModel):
    project_id: str
    status: str
    plan: ArchitecturePlanData
