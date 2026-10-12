from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse


class AccountsTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_register_creates_user(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newbie",
                "email": "newbie@example.com",
                "password1": "Str0ngPass!word",
                "password2": "Str0ngPass!word",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newbie").exists())
        user = User.objects.get(username="newbie")
        self.assertEqual(user.email, "newbie@example.com")

    def test_login_works(self):
        User.objects.create_user(username="loginuser", password="Str0ngPass!word")
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "loginuser", "password": "Str0ngPass!word"},
        )
        self.assertEqual(response.status_code, 302)
        protected = self.client.get(reverse("contacts:list"))
        self.assertEqual(protected.status_code, 200)

    def test_login_by_email(self):
        User.objects.create_user(
            username="mailuser",
            email="mailuser@example.com",
            password="Str0ngPass!word",
        )
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "mailuser@example.com", "password": "Str0ngPass!word"},
        )
        self.assertEqual(response.status_code, 302)
        protected = self.client.get(reverse("core:dashboard"))
        self.assertEqual(protected.status_code, 200)
