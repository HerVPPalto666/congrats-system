from datetime import date
from unittest.mock import patch

from django.contrib.auth.models import User

from contacts.models import Contact, Event
from greetings.generator import generate_unique_greeting
from greetings.models import GreetingDraft
from greetings.uniqueness import is_duplicate, text_hash
from social_graph.models import ContactRelation
from django.test import TestCase

FIXED_GREETING = "Дорогой друг, поздравляю с праздником и желаю успехов в любимых занятиях."


class GreetingGeneratorTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="guser", password="pass12345678")
        self.contact = Contact.objects.create(
            owner=self.user,
            full_name="Алексей Смирнов",
            gender=Contact.Gender.MALE,
            age=28,
            hobbies="бег",
            email="alex@example.com",
        )
        self.event = Event.objects.create(
            contact=self.contact,
            event_type=Event.EventType.BIRTHDAY,
            event_date=date(2025, 6, 1),
        )

    @patch("greetings.generator._call_llm", return_value=FIXED_GREETING)
    def test_generate_unique_greeting_creates_ready_draft(self, _mock_llm):
        draft = generate_unique_greeting(self.event)
        self.assertEqual(draft.status, GreetingDraft.Status.READY)
        self.assertEqual(draft.text, FIXED_GREETING)
        self.assertEqual(draft.source, "llm")


class UniquenessTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="u2", password="pass12345678")
        self.contact_a = Contact.objects.create(
            owner=self.user,
            full_name="Контакт А",
            gender=Contact.Gender.FEMALE,
            age=40,
            hobbies="книги",
            email="a@example.com",
        )
        self.contact_b = Contact.objects.create(
            owner=self.user,
            full_name="Контакт Б",
            gender=Contact.Gender.MALE,
            age=35,
            hobbies="фото",
            email="b@example.com",
        )
        ContactRelation.objects.create(
            from_contact=self.contact_a,
            to_contact=self.contact_b,
            relation_type=ContactRelation.RelationType.FRIEND,
        )
        self.event_a = Event.objects.create(
            contact=self.contact_a,
            event_type=Event.EventType.BIRTHDAY,
            event_date=date(2025, 3, 10),
        )
        Event.objects.create(
            contact=self.contact_b,
            event_type=Event.EventType.BIRTHDAY,
            event_date=date(2025, 4, 10),
        )

    def test_is_duplicate_in_social_circle(self):
        GreetingDraft.objects.create(
            event=self.event_a,
            text=FIXED_GREETING,
            normalized_hash=text_hash(FIXED_GREETING),
            status=GreetingDraft.Status.READY,
        )
        self.assertTrue(is_duplicate(FIXED_GREETING, self.contact_b))

    def test_text_hash_stable(self):
        h1 = text_hash("  Привет,   мир!!!  ")
        h2 = text_hash("привет мир")
        self.assertEqual(h1, h2)
