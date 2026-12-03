from app.agents.planner import create_plan
from app.agents.workers import run_task
from app.agents.reviewer import review_results
from app.orchestration.state import ExecutionState

LOW_CONFIDENCE_THRESHOLD = 0.65


def execute(request: str) -> dict:
    state = ExecutionState(request=request)
    state.log("orchestrator", "started")

    plan = create_plan(request)
    state.plan = plan.model_dump()
    state.log("planner", "plan_created", {"task_count": len(plan.tasks)})

    # Execute only the specialist tasks returned by the validated planner.
    for task in plan.tasks:
        result = run_task(task, request, state.results)
        state.results.append(result)
        state.log(
            task.specialist,
            "task_completed",
            {"task_id": task.id, "confidence": result.confidence},
        )

    review = review_results(request, state.results)
    low_confidence = [
        result.task_id
        for result in state.results
        if result.confidence < LOW_CONFIDENCE_THRESHOLD
    ]
    if low_confidence:
        review.approved = False
        review.rationale = (
            f"{review.rationale} Low-confidence task(s) require review: "
            + ", ".join(low_confidence)
        )
    review.requires_human_approval = True

    state.review = review.model_dump()
    state.log("reviewer", "review_completed", state.review)

    return {
        "request": request,
        "plan": state.plan,
        "results": [result.model_dump() for result in state.results],
        "review": state.review,
        "trace": state.trace,
        "execution_allowed": False,
    }
