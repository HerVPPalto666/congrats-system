from django.contrib.auth.models import User
from django.test import Client, TestCase

from contacts.models import Contact


class GraphDataTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="graphuser", password="pass12345678")

    def test_graph_data_requires_login(self):
        response = self.client.get("/graph/data/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_graph_data_empty_when_no_contacts(self):
        self.client.login(username="graphuser", password="pass12345678")
        response = self.client.get("/graph/data/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["empty"])
        self.assertEqual(payload["nodes"], [])
        self.assertIn("не найдены", payload["message"])

    def test_graph_data_returns_nodes_for_contacts(self):
        Contact.objects.create(
            owner=self.user,
            full_name="Елена Еленова",
            gender=Contact.Gender.FEMALE,
            age=33,
            hobbies="йога",
            email="elena@example.com",
        )
        Contact.objects.create(
            owner=self.user,
            full_name="Олег Олегов",
            gender=Contact.Gender.MALE,
            age=44,
            hobbies="шахматы",
            email="oleg@example.com",
        )
        self.client.login(username="graphuser", password="pass12345678")
        response = self.client.get("/graph/data/")
        payload = response.json()
        self.assertEqual(len(payload["nodes"]), 2)
        labels = {n["label"] for n in payload["nodes"]}
        self.assertEqual(labels, {"Елена Еленова", "Олег Олегов"})
