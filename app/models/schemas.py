from typing import Literal

from pydantic import BaseModel, Field, model_validator


class Task(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    specialist: Literal["research", "validator", "analyst", "drafter"]
    instruction: str = Field(min_length=5, max_length=2000)


class Plan(BaseModel):
    objective: str = Field(min_length=5, max_length=1000)
    tasks: list[Task] = Field(min_length=1, max_length=8)

    @model_validator(mode="after")
    def task_ids_must_be_unique(self):
        ids = [task.id for task in self.tasks]
        if len(ids) != len(set(ids)):
            raise ValueError("Task IDs must be unique")
        return self


class AgentResult(BaseModel):
    agent: str
    task_id: str
    output: str = Field(min_length=1)
    confidence: float = Field(ge=0, le=1)
    warnings: list[str] = Field(default_factory=list)


class Review(BaseModel):
    approved: bool
    rationale: str
    requires_human_approval: bool = True
