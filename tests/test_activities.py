from unittest import TestCase
from fastapi.testclient import TestClient
from src.app import app, activities


class RegistrationTests(TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        activities["Sample"] = {"participants": [], "max_participants": 1}
        self.addCleanup(activities.pop, "Sample")
        self.url = "/activities/Sample/signup"
        self.params = {"email": "student@example.org"}

    def test_round_trip(self):
        self.assertEqual(self.client.post(self.url, params=self.params).status_code, 200)
        self.assertEqual(self.client.get("/activities").json()["Sample"]["participants"], [self.params["email"]])
        self.assertEqual(self.client.delete(self.url, params=self.params).status_code, 200)
        self.assertEqual(activities["Sample"]["participants"], [])
        self.assertEqual(self.client.delete(self.url, params=self.params).status_code, 404)

    def test_duplicate_and_capacity(self):
        self.client.post(self.url, params=self.params)
        self.assertEqual(self.client.post(self.url, params=self.params).status_code, 400)
        self.assertEqual(self.client.post(self.url, params={"email": "another@example.org"}).status_code, 400)
        self.assertEqual(len(activities["Sample"]["participants"]), 1)

    def test_missing_activity(self):
        self.assertEqual(self.client.post("/activities/Unknown/signup", params=self.params).status_code, 404)
