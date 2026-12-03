from app.orchestration.state import ExecutionState

def test_state_records_trace_events():
    state=ExecutionState(request='Review a supplier delay')
    state.log('planner','plan_created',{'tasks':1})
    assert state.trace[0]['actor']=='planner'
    assert state.trace[0]['details']['tasks']==1
