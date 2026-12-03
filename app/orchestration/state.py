from dataclasses import dataclass,field
from datetime import datetime,timezone
from app.models.schemas import AgentResult

@dataclass
class ExecutionState:
    request:str
    plan:dict|None=None
    results:list[AgentResult]=field(default_factory=list)
    trace:list[dict]=field(default_factory=list)
    review:dict|None=None
    def log(self,actor,event,details=None):
        self.trace.append({'timestamp':datetime.now(timezone.utc).isoformat(),'actor':actor,'event':event,'details':details or {}})
