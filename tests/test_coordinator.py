
import pytest

from coordinator import Coordinator


@pytest.fixture
def requirements():
    return {
        "application": "Inventory Management",
        "size": "Small",
        "product_attributes": "May change over time",
        "transaction_support": True
    }


@pytest.fixture
def coordinator():
    return Coordinator()


def test_workers_are_registered(coordinator):
    assert "researcher" in coordinator.workers
    assert "reviewer" in coordinator.workers


def test_explicit_delegation(coordinator, requirements):
    response = coordinator.delegate(
        worker_name="researcher",
        task="Recommend a database",
        payload={"requirements": requirements}
    )

    assert response.status == "success"
    assert response.result["recommendation"] == "MongoDB"
    assert len(coordinator.message_history) == 2


def test_unknown_worker_is_rejected(coordinator):
    with pytest.raises(ValueError, match="Unknown worker"):
        coordinator.delegate(
            worker_name="unknown",
            task="Test task",
            payload={"data": "test"}
        )


def test_empty_payload_is_rejected(coordinator):
    with pytest.raises(ValueError, match="non-empty"):
        coordinator.delegate(
            worker_name="researcher",
            task="Test task",
            payload={}
        )


def test_worker_handoff(coordinator, requirements):
    researcher_response = coordinator.delegate(
        worker_name="researcher",
        task="Recommend a database",
        payload={"requirements": requirements}
    )

    reviewer_response = coordinator.handoff(
        from_worker="researcher",
        to_worker="reviewer",
        task="Review the recommendation",
        payload={"requirements": requirements},
        previous_result=researcher_response.result
    )

    assert reviewer_response.status == "success"
    assert reviewer_response.result["recommendation"] == "SQLite"

    handoff_events = [
        event for event in coordinator.trace
        if event["event"] == "worker_handoff"
    ]
    assert len(handoff_events) == 1


def test_conflict_resolution_selects_mongodb(requirements):
    recommendations = [
        {"recommendation": "MongoDB"},
        {"recommendation": "SQLite"}
    ]

    result = Coordinator.resolve_conflict(
        requirements,
        recommendations
    )

    assert result["status"] == "resolved"
    assert result["decision"] == "MongoDB"


def test_conflict_resolution_selects_sqlite():
    requirements = {
        "product_attributes": "Fixed",
        "transaction_support": True
    }

    recommendations = [
        {"recommendation": "MongoDB"},
        {"recommendation": "SQLite"}
    ]

    result = Coordinator.resolve_conflict(
        requirements,
        recommendations
    )

    assert result["decision"] == "SQLite"


def test_conflict_without_clear_rule_is_unresolved():
    requirements = {
        "product_attributes": "Unknown",
        "transaction_support": False
    }

    recommendations = [
        {"recommendation": "MongoDB"},
        {"recommendation": "SQLite"}
    ]

    result = Coordinator.resolve_conflict(
        requirements,
        recommendations
    )

    assert result["status"] == "unresolved"
    assert result["decision"] is None


def test_complete_workflow(coordinator, requirements):
    result = coordinator.run_workflow(requirements)

    assert result["conflict_detected"] is True
    assert result["resolution"]["status"] == "resolved"
    assert result["resolution"]["decision"] == "MongoDB"
    assert result["message_count"] == 4

    event_names = [
        event["event"] for event in result["trace"]
    ]

    assert "delegation" in event_names
    assert "worker_handoff" in event_names
    assert "conflict_detection" in event_names
    assert "conflict_resolution" in event_names
