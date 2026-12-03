from fastapi import APIRouter,HTTPException
from pydantic import BaseModel,Field
from app.orchestration.engine import execute
router=APIRouter()
class OrchestrationRequest(BaseModel):
    request:str=Field(min_length=5,max_length=4000)
@router.post('/orchestrate')
def orchestrate(payload:OrchestrationRequest):
    try: return execute(payload.request)
    except Exception as exc: raise HTTPException(status_code=500,detail=str(exc))
