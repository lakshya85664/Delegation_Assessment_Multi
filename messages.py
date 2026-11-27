
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Message:
    """Structured communication between agents."""

    sender: str
    receiver: str
    task: str
    payload: dict[str, Any] = field(default_factory=dict)
    status: str = "pending"
    result: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

    def __post_init__(self):
        if not self.sender.strip():
            raise ValueError("Sender cannot be empty.")

        if not self.receiver.strip():
            raise ValueError("Receiver cannot be empty.")

        if not self.task.strip():
            raise ValueError("Task cannot be empty.")

        if not isinstance(self.payload, dict):
            raise TypeError("Payload must be a dictionary.")

        if self.status not in {"pending", "success", "error"}:
            raise ValueError("Invalid message status.")

        if not isinstance(self.result, dict):
            raise TypeError("Result must be a dictionary.")

        if self.status == "error" and not self.error:
            raise ValueError("Error details are required for error messages.")

    def to_dict(self) -> dict[str, Any]:
        """Convert the message into a serializable dictionary."""

        return {
            "sender": self.sender,
            "receiver": self.receiver,
            "task": self.task,
            "payload": self.payload,
            "status": self.status,
            "result": self.result,
            "error": self.error,
        }

    def display(self) -> None:
        """Display the message for execution tracing."""

        print("\n[MESSAGE]")
        print(f"Sender   : {self.sender}")
        print(f"Receiver : {self.receiver}")
        print(f"Task     : {self.task}")
        print(f"Status   : {self.status}")
        print(f"Payload  : {self.payload}")
