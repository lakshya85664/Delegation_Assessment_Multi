
import pytest

from coordinator import Coordinator


def test_invalid_requirements_rejected():
    coordinator = Coordinator()

    with pytest.raises(ValueError):
        coordinator.run_workflow({})


def test_same_worker_handoff_rejected():
    coordinator = Coordinator()

    with pytest.raises(ValueError, match="must differ"):
        coordinator.handoff(
            from_worker="researcher",
            to_worker="researcher",
            task="Test handoff",
            payload={"requirements": {"application": "Test"}},
            previous_result={"recommendation": "MongoDB"}
        )


def test_unknown_handoff_destination_rejected():
    coordinator = Coordinator()

    with pytest.raises(ValueError, match="Unknown destination"):
        coordinator.handoff(
            from_worker="researcher",
            to_worker="unknown",
            task="Test handoff",
            payload={"requirements": {"application": "Test"}},
            previous_result={"recommendation": "MongoDB"}
        )


def test_conflict_with_empty_recommendations_rejected():
    with pytest.raises(ValueError, match="At least one recommendation"):
        Coordinator.resolve_conflict(
            requirements={"application": "Inventory"},
            recommendations=[]
        )


def test_identical_recommendations_produce_agreement():
    result = Coordinator.resolve_conflict(
        requirements={"application": "Inventory"},
        recommendations=[
            {"recommendation": "SQLite"},
            {"recommendation": "SQLite"}
        ]
    )

    assert result["status"] == "agreement"
    assert result["decision"] == "SQLite"
