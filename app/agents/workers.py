from app.llm import complete_json
from app.models.schemas import AgentResult,Task

PROMPTS={
'research':'Extract relevant facts and unknowns. Do not invent facts.',
'validator':'Check the supplied request and findings for missing information, contradictions, and risk.',
'analyst':'Analyze the available findings and state assumptions clearly.',
'drafter':'Produce a concise, actionable draft based only on supplied evidence.'}

def run_task(task:Task,request:str,prior_results:list[AgentResult])->AgentResult:
    context='\n'.join(r.output for r in prior_results)
    data=complete_json('Return JSON with output, confidence (0 to 1), and warnings (array). '+PROMPTS[task.specialist],f'Request: {request}\nTask: {task.instruction}\nPrior results: {context}')
    return AgentResult(agent=task.specialist,task_id=task.id,**data)
