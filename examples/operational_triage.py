"""Run a live multi-agent operational triage example.

Requires the provider API key configured in .env. Run from the repository root:
    python examples/operational_triage.py
"""
import json

from app.orchestration.engine import execute


def main() -> None:
    request = (
        "A supplier delivery is three days late. Review the operational issue, "
        "identify information we should confirm, assess the risks, and draft "
        "a professional update for the internal operations team. Do not send it."
    )
    result = execute(request)

    print("\n=== ORCHESTRATION PLAN ===")
    print(json.dumps(result["plan"], indent=2))
    print("\n=== SPECIALIST RESULTS ===")
    for item in result["results"]:
        print(f"\n[{item['agent']}] confidence={item['confidence']:.2f}")
        print(item["output"])
        if item["warnings"]:
            print("Warnings: " + "; ".join(item["warnings"]))

    print("\n=== REVIEW ===")
    print(json.dumps(result["review"], indent=2))
    print("\n=== EXECUTION SAFETY ===")
    print(f"execution_allowed: {result['execution_allowed']}")
    print(f"requires_human_approval: {result['review']['requires_human_approval']}")
    print("\n=== TRACE ===")
    print(json.dumps(result["trace"], indent=2))


if __name__ == "__main__":
    main()
