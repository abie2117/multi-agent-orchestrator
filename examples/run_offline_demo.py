"""Deterministic multi-agent workflow simulation with no provider API calls.

Run from the repository root: python examples/run_offline_demo.py
All agent outputs are fixtures for demonstrating orchestration and safety gates.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.models.schemas import AgentResult, Plan, Review, Task
from app.orchestration.state import ExecutionState


def execute_offline(request: str) -> dict:
    state = ExecutionState(request=request)
    state.log("orchestrator", "started", {"mode": "offline_simulation"})

    plan = Plan(
        objective="Assess the delayed supplier delivery and prepare an internal update.",
        tasks=[
            Task(id="research-1", specialist="research", instruction="List known facts and unknowns about the delayed delivery."),
            Task(id="validator-1", specialist="validator", instruction="Identify operational risks and information requiring confirmation."),
            Task(id="drafter-1", specialist="drafter", instruction="Draft an internal update using only the supplied scenario."),
        ],
    )
    state.plan = plan.model_dump()
    state.log("planner", "plan_created", {"task_count": len(plan.tasks)})

    fixtures = {
        "research": (
            "Known: the supplier delivery is reported as three days late. Unknown: revised ETA, cause, affected items, and downstream impact.",
            0.91,
            ["Supplier facts have not been independently verified."],
        ),
        "validator": (
            "Confirm the revised ETA, shipment status, affected purchase order lines, and any customer or production impact before committing to a recovery plan.",
            0.88,
            ["Do not infer the cause of the delay."],
        ),
        "drafter": (
            "The supplier delivery is currently three days behind schedule. We are confirming the revised arrival time and assessing any operational impact. We will share an update once those details are verified.",
            0.90,
            ["Draft only; not sent."],
        ),
    }

    for task in plan.tasks:
        output, confidence, warnings = fixtures[task.specialist]
        result = AgentResult(
            agent=task.specialist,
            task_id=task.id,
            output=output,
            confidence=confidence,
            warnings=warnings,
        )
        state.results.append(result)
        state.log(task.specialist, "task_completed", {"task_id": task.id, "confidence": confidence})

    review = Review(
        approved=True,
        rationale="The simulated outputs are consistent, identify unknowns, and keep the draft conditional on verification.",
        requires_human_approval=True,
    )
    state.review = review.model_dump()
    state.log("reviewer", "review_completed", state.review)

    return {
        "request": request,
        "plan": state.plan,
        "results": [item.model_dump() for item in state.results],
        "review": state.review,
        "trace": state.trace,
        "execution_allowed": False,
    }


def main() -> None:
    request = (
        "A supplier delivery is three days late. Identify what must be confirmed, "
        "assess operational risks, and draft an internal update. Do not send it."
    )
    result = execute_offline(request)
    print("OFFLINE MODE: deterministic simulated agent outputs; no LLM or API calls.")
    print("\n=== PLAN ===")
    print(json.dumps(result["plan"], indent=2))
    print("\n=== SPECIALIST RESULTS ===")
    for item in result["results"]:
        print(f"\n[{item['agent']}] confidence={item['confidence']:.2f}")
        print(item["output"])
        print("Warnings: " + "; ".join(item["warnings"]))
    print("\n=== REVIEW ===")
    print(json.dumps(result["review"], indent=2))
    print("\n=== SAFETY GATE ===")
    print(f"execution_allowed: {result['execution_allowed']}")
    print(f"requires_human_approval: {result['review']['requires_human_approval']}")
    print("\n=== TRACE ===")
    print(json.dumps(result["trace"], indent=2))


if __name__ == "__main__":
    main()
