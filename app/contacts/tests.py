from django.contrib.auth.models import User
from django.test import Client, TestCase

from contacts.forms import ContactForm


class ContactFormTests(TestCase):
    def _valid_data(self, **overrides):
        data = {
            "full_name": "Пётр Петров",
            "gender": "male",
            "age": 30,
            "hobbies": "музыка, спорт",
            "email": "petr@example.com",
        }
        data.update(overrides)
        return data

    def test_valid_contact_create_via_form(self):
        form = ContactForm(data=self._valid_data())
        self.assertTrue(form.is_valid(), form.errors)
        contact = form.save(commit=False)
        contact.owner = User.objects.create_user(username="owner1", password="pass12345678")
        contact.save()
        self.assertEqual(contact.full_name, "Пётр Петров")
        self.assertEqual(contact.age, 30)

    def test_age_minus_one_invalid(self):
        form = ContactForm(data=self._valid_data(age=-1))
        self.assertFalse(form.is_valid())
        self.assertIn("age", form.errors)

    def test_age_121_invalid(self):
        form = ContactForm(data=self._valid_data(age=121))
        self.assertFalse(form.is_valid())
        self.assertIn("age", form.errors)

    def test_empty_full_name_invalid(self):
        form = ContactForm(data=self._valid_data(full_name="   "))
        self.assertFalse(form.is_valid())
        self.assertIn("full_name", form.errors)


class ContactListViewTests(TestCase):
    def test_list_view_requires_login(self):
        client = Client()
        response = client.get("/contacts/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)
