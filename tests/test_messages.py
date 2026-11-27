
import unittest

from messages import Message


class TestMessage(unittest.TestCase):

    def test_valid_message(self):
        message = Message(
            sender="Coordinator",
            receiver="Researcher",
            task="research_topic",
            payload={"topic": "AI Agents"}
        )

        self.assertEqual(message.sender, "Coordinator")
        self.assertEqual(message.receiver, "Researcher")
        self.assertEqual(message.status, "pending")

    def test_message_to_dictionary(self):
        message = Message(
            sender="Coordinator",
            receiver="Reviewer",
            task="review_result",
            payload={"finding": "Result A"}
        )

        data = message.to_dict()

        self.assertEqual(data["sender"], "Coordinator")
        self.assertEqual(data["receiver"], "Reviewer")
        self.assertEqual(data["payload"]["finding"], "Result A")

    def test_empty_sender_rejected(self):
        with self.assertRaises(ValueError):
            Message(
                sender="",
                receiver="Researcher",
                task="research"
            )

    def test_invalid_status_rejected(self):
        with self.assertRaises(ValueError):
            Message(
                sender="Coordinator",
                receiver="Researcher",
                task="research",
                status="unknown"
            )

    def test_error_requires_details(self):
        with self.assertRaises(ValueError):
            Message(
                sender="Researcher",
                receiver="Coordinator",
                task="research",
                status="error"
            )


if __name__ == "__main__":
    unittest.main()
