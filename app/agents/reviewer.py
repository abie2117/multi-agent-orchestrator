from app.llm import complete_json
from app.models.schemas import AgentResult,Review

def review_results(request:str,results:list[AgentResult])->Review:
    payload=[r.model_dump() for r in results]
    data=complete_json('Review the agent outputs for factual support, completeness, contradictions, and safety. Return JSON: approved, rationale, requires_human_approval. Never authorize external side effects.',f'Request: {request}\nResults: {payload}')
    data['requires_human_approval']=True
    return Review.model_validate(data)
