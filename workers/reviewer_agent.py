
from messages import Message
from workers.base_worker import BaseWorker


class ReviewerAgent(BaseWorker):
    """Independently evaluates the scenario and recommendation."""

    def __init__(self):
        super().__init__(
            name="Reviewer",
            responsibility="Evaluate the task and provide an independent recommendation."
        )

    def execute(self, message: Message) -> Message:
        if message.receiver != self.name:
            raise ValueError("Message is not addressed to Reviewer.")

        requirements = message.payload.get("requirements")

        if not isinstance(requirements, dict):
            raise ValueError("Requirements must be provided as a dictionary.")

        if not requirements:
            raise ValueError("Requirements cannot be empty.")

        # Independent simulated assessment.
        result = {
            "agent": self.name,
            "recommendation": "SQLite",
            "confidence": 0.76,
            "evidence": [
                "Relational data structure",
                "ACID transaction support",
                "Simple deployment for a small application"
            ],
            "reasoning": (
                "SQLite is recommended because the sample application "
                "is small and benefits from simple deployment and transactions."
            )
        }

        return Message(
            sender=self.name,
            receiver=message.sender,
            task=message.task,
            payload=message.payload,
            status="success",
            result=result
        )
