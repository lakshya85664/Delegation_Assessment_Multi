
import json
from pathlib import Path

from coordinator import Coordinator


def main():
    print("=" * 65)
    print("DELEGATION ASSESSMENT")
    print("Multi-Agent Database Recommendation Workflow")
    print("=" * 65)

    requirements = {
        "application": "Inventory Management",
        "size": "Small",
        "product_attributes": "May change over time",
        "transaction_support": True
    }

    coordinator = Coordinator()

    print("\n[STEP 1] Application Requirements")
    print(json.dumps(requirements, indent=4))

    print("\n[STEP 2] Executing Multi-Agent Workflow")

    result = coordinator.run_workflow(requirements)

    print("\n[STEP 3] Researcher Recommendation")
    print(json.dumps(result["researcher_result"], indent=4))

    print("\n[STEP 4] Reviewer Recommendation")
    print(json.dumps(result["reviewer_result"], indent=4))

    print("\n[STEP 5] Conflict Detection")
    print(f"Conflict detected: {result['conflict_detected']}")

    print("\n[STEP 6] Conflict Resolution")
    print(json.dumps(result["resolution"], indent=4))

    print("\n[STEP 7] Workflow Summary")
    print(f"Messages exchanged: {result['message_count']}")
    print(f"Trace events: {len(result['trace'])}")

    evidence = {
        "assessment": "Delegation Assessment",
        "scenario": "Inventory Management Database Recommendation",
        "requirements": requirements,
        "workflow_result": result,
        "message_history": [
            message.to_dict()
            for message in coordinator.message_history
        ],
        "execution_summary": {
            "registered_workers": list(coordinator.workers.keys()),
            "messages_exchanged": len(coordinator.message_history),
            "trace_events": len(coordinator.trace),
            "conflict_detected": result["conflict_detected"],
            "final_status": result["resolution"]["status"],
            "final_decision": result["resolution"]["decision"]
        }
    }

    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    evidence_path = output_dir / "execution_evidence.json"

    with evidence_path.open("w", encoding="utf-8") as file:
        json.dump(evidence, file, indent=4)

    print("\n[STEP 8] Evidence Generated")
    print(f"File: {evidence_path.resolve()}")

    print("\n" + "=" * 65)
    print("WORKFLOW COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    main()
