from datetime import date
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, override_settings

from contacts.models import Contact, Event
from greetings.models import GreetingDraft
from mailer.models import EmailDispatch
from mailer.services import queue_greeting, send_dispatch


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class MailerSendTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username="mailuser", password="pass12345678")
        contact = Contact.objects.create(
            owner=user,
            full_name="Мария Марова",
            gender=Contact.Gender.FEMALE,
            age=22,
            hobbies="танцы",
            email="maria@example.com",
        )
        event = Event.objects.create(
            contact=contact,
            event_type=Event.EventType.BIRTHDAY,
            event_date=date(2025, 12, 1),
        )
        self.greeting = GreetingDraft.objects.create(
            event=event,
            text="С днём рождения!",
            normalized_hash="abc",
            status=GreetingDraft.Status.READY,
        )

    def test_queue_and_send_marks_sent_and_outbox(self):
        dispatch = queue_greeting(self.greeting)
        self.greeting.refresh_from_db()
        self.assertEqual(self.greeting.status, GreetingDraft.Status.QUEUED)
        self.assertEqual(dispatch.status, EmailDispatch.Status.PENDING)
        send_dispatch(dispatch)
        dispatch.refresh_from_db()
        self.greeting.refresh_from_db()
        self.assertEqual(dispatch.status, EmailDispatch.Status.SENT)
        self.assertEqual(self.greeting.status, GreetingDraft.Status.SENT)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["maria@example.com"])

    @override_settings(EMAIL_MAX_RETRIES=3)
    @patch("mailer.services.time.sleep")
    @patch("mailer.services.send_mail")
    def test_send_dispatch_retries_then_succeeds(self, mock_send_mail, _mock_sleep):
        mock_send_mail.side_effect = [RuntimeError("smtp down"), 1]
        dispatch = queue_greeting(self.greeting)
        send_dispatch(dispatch)
        dispatch.refresh_from_db()
        self.greeting.refresh_from_db()
        self.assertEqual(dispatch.status, EmailDispatch.Status.SENT)
        self.assertEqual(dispatch.attempts, 2)
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(mock_send_mail.call_count, 2)

    @override_settings(EMAIL_MAX_RETRIES=2)
    @patch("mailer.services.time.sleep")
    @patch("mailer.services.send_mail", side_effect=RuntimeError("permanent fail"))
    def test_send_dispatch_error_after_max_retries(self, _mock_send, _mock_sleep):
        dispatch = queue_greeting(self.greeting)
        send_dispatch(dispatch)
        dispatch.refresh_from_db()
        self.greeting.refresh_from_db()
        self.assertEqual(dispatch.status, EmailDispatch.Status.ERROR)
        self.assertEqual(dispatch.attempts, 2)
        self.assertIn("permanent fail", dispatch.last_error)
        self.assertEqual(self.greeting.status, GreetingDraft.Status.QUEUED)
