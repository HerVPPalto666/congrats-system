from __future__ import annotations

import logging
import time
from datetime import date

from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from greetings.models import GreetingDraft
from mailer.models import EmailDispatch

logger = logging.getLogger("mailer")


def queue_greeting(greeting: GreetingDraft, scheduled_for: date | None = None) -> EmailDispatch:
    contact = greeting.event.contact
    subject = f"Поздравление: {greeting.event.get_event_type_display()}"
    dispatch = EmailDispatch.objects.create(
        greeting=greeting,
        to_email=contact.email,
        subject=subject,
        status=EmailDispatch.Status.PENDING,
        scheduled_for=scheduled_for or greeting.event.event_date,
    )
    greeting.status = GreetingDraft.Status.QUEUED
    greeting.save(update_fields=["status", "updated_at"])
    return dispatch


def send_dispatch(dispatch: EmailDispatch) -> EmailDispatch:
    max_retries = settings.EMAIL_MAX_RETRIES
    greeting = dispatch.greeting
    body = greeting.text

    while dispatch.attempts < max_retries:
        dispatch.attempts += 1
        try:
            send_mail(
                subject=dispatch.subject,
                message=body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[dispatch.to_email],
                fail_silently=False,
            )
            dispatch.status = EmailDispatch.Status.SENT
            dispatch.last_error = ""
            dispatch.sent_at = timezone.now()
            dispatch.save()
            greeting.status = GreetingDraft.Status.SENT
            greeting.save(update_fields=["status", "updated_at"])
            logger.info("Sent dispatch #%s to %s", dispatch.pk, dispatch.to_email)
            return dispatch
        except Exception as exc:
            dispatch.last_error = str(exc)
            dispatch.status = EmailDispatch.Status.ERROR
            dispatch.save()
            logger.error("Dispatch #%s attempt %s failed: %s", dispatch.pk, dispatch.attempts, exc)
            if dispatch.attempts < max_retries:
                time.sleep(min(2 ** dispatch.attempts, 8))

    return dispatch


def send_due_dispatches(on_date: date | None = None) -> int:
    target = on_date or timezone.localdate()
    qs = EmailDispatch.objects.filter(
        scheduled_for=target,
        status__in=[EmailDispatch.Status.PENDING, EmailDispatch.Status.ERROR],
    ).select_related("greeting", "greeting__event", "greeting__event__contact")
    sent = 0
    for dispatch in qs:
        if dispatch.status == EmailDispatch.Status.ERROR and dispatch.attempts >= settings.EMAIL_MAX_RETRIES:
            continue
        result = send_dispatch(dispatch)
        if result.status == EmailDispatch.Status.SENT:
            sent += 1
    return sent
