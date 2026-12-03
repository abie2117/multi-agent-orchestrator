from app.agents.planner import create_plan
from app.agents.workers import run_task
from app.agents.reviewer import review_results
from app.orchestration.state import ExecutionState

def execute(request:str)->dict:
    state=ExecutionState(request=request); state.log('orchestrator','started')
    plan=create_plan(request); state.plan=plan.model_dump(); state.log('planner','plan_created',{'task_count':len(plan.tasks)})
    for task in plan.tasks:
        result=run_task(task,request,state.results); state.results.append(result)
        state.log(task.specialist,'task_completed',{'task_id':task.id,'confidence':result.confidence})
    review=review_results(request,state.results); state.review=review.model_dump()
    state.log('reviewer','review_completed',state.review)
    return {'request':request,'plan':state.plan,'results':[r.model_dump() for r in state.results], 'review':state.review,'trace':state.trace,'execution_allowed':False}
