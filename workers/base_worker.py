
from abc import ABC, abstractmethod

from messages import Message


class BaseWorker(ABC):
    """Base class for all specialized worker agents."""

    def __init__(self, name: str, responsibility: str):
        if not name.strip():
            raise ValueError("Worker name cannot be empty.")

        self.name = name
        self.responsibility = responsibility

    @abstractmethod
    def execute(self, message: Message) -> Message:
        """Execute the assigned task and return a response message."""
        raise NotImplementedError
