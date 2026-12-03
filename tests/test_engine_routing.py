from app.agents import planner, reviewer, workers
from app.models.schemas import AgentResult, Plan, Review, Task
from app.orchestration import engine


def test_engine_routes_only_planned_specialists(monkeypatch):
    plan = Plan(
        objective="Prepare a supplier response",
        tasks=[
            Task(id="t1", specialist="research", instruction="Find known delivery facts"),
            Task(id="t2", specialist="drafter", instruction="Draft a response from findings"),
        ],
    )
    called = []

    monkeypatch.setattr(planner, "create_plan", lambda request: plan)

    def fake_run_task(task, request, prior_results):
        called.append(task.specialist)
        return AgentResult(
            agent=task.specialist,
            task_id=task.id,
            output="Evidence-based result",
            confidence=0.9,
            warnings=[],
        )

    monkeypatch.setattr(workers, "run_task", fake_run_task)
    monkeypatch.setattr(
        reviewer,
        "review_results",
        lambda request, results: Review(
            approved=True, rationale="Consistent", requires_human_approval=False
        ),
    )

    result = engine.execute("Review a delayed supplier delivery")
    assert called == ["research", "drafter"]
    assert len(result["results"]) == 2
    assert result["execution_allowed"] is False
    assert result["review"]["requires_human_approval"] is True


def test_low_confidence_forces_review_and_no_execution(monkeypatch):
    plan = Plan(
        objective="Assess supplier risk",
        tasks=[Task(id="t1", specialist="analyst", instruction="Assess the delivery risk")],
    )
    monkeypatch.setattr(planner, "create_plan", lambda request: plan)
    monkeypatch.setattr(
        workers,
        "run_task",
        lambda task, request, prior: AgentResult(
            agent=task.specialist,
            task_id=task.id,
            output="Uncertain assessment",
            confidence=0.4,
            warnings=[],
        ),
    )
    monkeypatch.setattr(
        reviewer,
        "review_results",
        lambda request, results: Review(
            approved=True, rationale="Reviewed", requires_human_approval=True
        ),
    )

    result = engine.execute("Assess the supplier delivery risk")
    assert result["review"]["approved"] is False
    assert "t1" in result["review"]["rationale"]
    assert result["execution_allowed"] is False
