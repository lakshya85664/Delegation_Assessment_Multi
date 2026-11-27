
from messages import Message
from workers.researcher_agent import ResearcherAgent
from workers.reviewer_agent import ReviewerAgent


class Coordinator:
    """Coordinates specialized workers and resolves conflicting results."""

    def __init__(self):
        self.workers = {
            "researcher": ResearcherAgent(),
            "reviewer": ReviewerAgent()
        }

        self.message_history = []
        self.trace = []

    def delegate(self, worker_name: str, task: str, payload: dict) -> Message:
        """Send a task to a specifically selected worker."""

        if worker_name not in self.workers:
            raise ValueError(f"Unknown worker: {worker_name}")

        if not isinstance(payload, dict) or not payload:
            raise ValueError("Task payload must be a non-empty dictionary.")

        worker = self.workers[worker_name]

        request = Message(
            sender="Coordinator",
            receiver=worker.name,
            task=task,
            payload=payload
        )

        self.message_history.append(request)
        self.trace.append({
            "event": "delegation",
            "sender": request.sender,
            "receiver": request.receiver,
            "task": request.task
        })

        try:
            response = worker.execute(request)
        except Exception as exc:
            error_response = Message(
                sender=worker.name,
                receiver="Coordinator",
                task=task,
                payload=payload,
                status="error",
                error=str(exc)
            )
            self.message_history.append(error_response)
            self.trace.append({
                "event": "worker_error",
                "worker": worker.name,
                "error": str(exc)
            })
            raise

        self.message_history.append(response)
        self.trace.append({
            "event": "worker_response",
            "sender": response.sender,
            "receiver": response.receiver,
            "status": response.status
        })

        return response

    def handoff(
        self,
        from_worker: str,
        to_worker: str,
        task: str,
        payload: dict,
        previous_result: dict
    ) -> Message:
        """Pass one worker's result as context to another worker."""

        if from_worker not in self.workers:
            raise ValueError(f"Unknown source worker: {from_worker}")

        if to_worker not in self.workers:
            raise ValueError(f"Unknown destination worker: {to_worker}")

        if from_worker == to_worker:
            raise ValueError("Source and destination workers must differ.")

        handoff_payload = {
            **payload,
            "previous_result": previous_result,
            "handoff_from": self.workers[from_worker].name
        }

        self.trace.append({
            "event": "worker_handoff",
            "sender": self.workers[from_worker].name,
            "receiver": self.workers[to_worker].name,
            "task": task
        })

        return self.delegate(to_worker, task, handoff_payload)

    @staticmethod
    def resolve_conflict(requirements: dict, recommendations: list) -> dict:
        """Resolve different recommendations using application requirements."""

        if not isinstance(requirements, dict) or not requirements:
            raise ValueError("Requirements must be a non-empty dictionary.")

        if not recommendations:
            raise ValueError("At least one recommendation is required.")

        unique_choices = {
            item.get("recommendation")
            for item in recommendations
            if isinstance(item, dict) and item.get("recommendation")
        }

        if not unique_choices:
            raise ValueError("No valid recommendations were supplied.")

        if len(unique_choices) == 1:
            return {
                "status": "agreement",
                "decision": next(iter(unique_choices)),
                "rule": "Both workers provided the same recommendation."
            }

        attributes_change = requirements.get("product_attributes")
        transaction_support = requirements.get("transaction_support")

        if attributes_change == "May change over time":
            decision = "MongoDB"
            rule = (
                "Choose MongoDB when product attributes may change "
                "over time, because a flexible document structure "
                "fits this requirement."
            )
        elif transaction_support is True:
            decision = "SQLite"
            rule = (
                "Choose SQLite when attributes are not known to change "
                "over time and transactional support is required."
            )
        else:
            return {
                "status": "unresolved",
                "decision": None,
                "rule": "The supplied requirements do not establish a clear winner."
            }

        return {
            "status": "resolved",
            "decision": decision,
            "rule": rule,
            "conflicting_recommendations": sorted(unique_choices)
        }

    def run_workflow(self, requirements: dict) -> dict:
        """Run the complete delegation and conflict-resolution workflow."""

        if not isinstance(requirements, dict) or not requirements:
            raise ValueError("Requirements must be a non-empty dictionary.")

        task = "Recommend a database for the inventory management application."

        # Step 1: Coordinator delegates to Researcher.
        researcher_response = self.delegate(
            worker_name="researcher",
            task=task,
            payload={"requirements": requirements}
        )

        # Step 2: Researcher's result is handed to Reviewer.
        reviewer_response = self.handoff(
            from_worker="researcher",
            to_worker="reviewer",
            task="Review the database recommendation independently.",
            payload={"requirements": requirements},
            previous_result=researcher_response.result
        )

        # Step 3: Coordinator compares the two recommendations.
        recommendations = [
            researcher_response.result,
            reviewer_response.result
        ]

        choices = {
            item.get("recommendation")
            for item in recommendations
        }

        conflict_detected = len(choices) > 1

        self.trace.append({
            "event": "conflict_detection",
            "conflict_detected": conflict_detected,
            "recommendations": sorted(choices)
        })

        # Step 4: Resolve the conflict if necessary.
        resolution = self.resolve_conflict(
            requirements=requirements,
            recommendations=recommendations
        )

        self.trace.append({
            "event": "conflict_resolution",
            "status": resolution["status"],
            "decision": resolution["decision"]
        })

        return {
            "task": task,
            "researcher_result": researcher_response.result,
            "reviewer_result": reviewer_response.result,
            "conflict_detected": conflict_detected,
            "resolution": resolution,
            "message_count": len(self.message_history),
            "trace": self.trace
        }
