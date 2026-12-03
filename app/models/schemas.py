from pydantic import BaseModel,Field
from typing import Literal

class Task(BaseModel):
    id:str
    specialist:Literal['research','validator','analyst','drafter']
    instruction:str

class Plan(BaseModel):
    objective:str
    tasks:list[Task]=Field(default_factory=list)

class AgentResult(BaseModel):
    agent:str
    task_id:str
    output:str
    confidence:float=Field(ge=0,le=1)
    warnings:list[str]=Field(default_factory=list)

class Review(BaseModel):
    approved:bool
    rationale:str
    requires_human_approval:bool=True
