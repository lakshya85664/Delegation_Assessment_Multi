
import unittest

from messages import Message
from workers.researcher_agent import ResearcherAgent
from workers.reviewer_agent import ReviewerAgent


class TestWorkerAgents(unittest.TestCase):

    def setUp(self):
        self.researcher = ResearcherAgent()
        self.reviewer = ReviewerAgent()

        self.payload = {
            "requirements": {
                "application": "Inventory Management",
                "size": "Small",
                "product_attributes": "May change over time",
                "transaction_support": True
            }
        }

    def test_researcher_recommendation(self):
        message = Message(
            sender="Coordinator",
            receiver="Researcher",
            task="technology_recommendation",
            payload=self.payload
        )

        response = self.researcher.execute(message)

        self.assertEqual(response.status, "success")
        self.assertEqual(response.result["recommendation"], "MongoDB")
        self.assertEqual(response.sender, "Researcher")

    def test_reviewer_recommendation(self):
        message = Message(
            sender="Coordinator",
            receiver="Reviewer",
            task="technology_recommendation",
            payload=self.payload
        )

        response = self.reviewer.execute(message)

        self.assertEqual(response.status, "success")
        self.assertEqual(response.result["recommendation"], "SQLite")
        self.assertEqual(response.sender, "Reviewer")

    def test_workers_produce_conflicting_results(self):
        researcher_message = Message(
            sender="Coordinator",
            receiver="Researcher",
            task="recommend",
            payload=self.payload
        )

        reviewer_message = Message(
            sender="Coordinator",
            receiver="Reviewer",
            task="recommend",
            payload=self.payload
        )

        researcher_result = self.researcher.execute(researcher_message)
        reviewer_result = self.reviewer.execute(reviewer_message)

        self.assertNotEqual(
            researcher_result.result["recommendation"],
            reviewer_result.result["recommendation"]
        )

    def test_wrong_receiver_rejected(self):
        message = Message(
            sender="Coordinator",
            receiver="UnknownWorker",
            task="recommend",
            payload=self.payload
        )

        with self.assertRaises(ValueError):
            self.researcher.execute(message)


if __name__ == "__main__":
    unittest.main()
