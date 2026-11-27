
from messages import Message
from workers.base_worker import BaseWorker


class ResearcherAgent(BaseWorker):
    """Analyzes requirements and proposes a technology."""

    def __init__(self):
        super().__init__(
            name="Researcher",
            responsibility="Analyze application requirements and recommend technology."
        )

    def execute(self, message: Message) -> Message:
        if message.receiver != self.name:
            raise ValueError("Message is not addressed to Researcher.")

        requirements = message.payload.get("requirements")

        if not isinstance(requirements, dict):
            raise ValueError("Requirements must be provided as a dictionary.")

        if not requirements:
            raise ValueError("Requirements cannot be empty.")

        # Simulated assessment based on the supplied scenario.
        result = {
            "agent": self.name,
            "recommendation": "MongoDB",
            "confidence": 0.82,
            "evidence": [
                "Flexible document structure",
                "Convenient handling of evolving product attributes",
                "Document-oriented data model"
            ],
            "reasoning": (
                "MongoDB is recommended because the sample inventory "
                "scenario includes product attributes that may evolve."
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
