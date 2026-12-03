from app.llm import complete_json
from app.models.schemas import Plan

SYSTEM='You are a workflow planner. Return JSON with objective and tasks. Each task needs id, specialist (research, validator, analyst, drafter), and instruction. Use only necessary tasks.'
def create_plan(request:str)->Plan:
    data=complete_json(SYSTEM,request)
    return Plan.model_validate(data)
