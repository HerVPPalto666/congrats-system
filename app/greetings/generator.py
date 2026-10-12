from __future__ import annotations

import logging
import random

import requests
from django.conf import settings

from contacts.models import Contact, Event
from greetings.models import GreetingDraft
from greetings.uniqueness import is_duplicate, text_hash

logger = logging.getLogger("greetings")

TEMPLATES = [
    "Дорогой(ая) {name}! В твои {age} пусть {hobby} приносит ещё больше радости. С {event}!",
    "{name}, поздравляю с {event}! Пусть увлечение «{hobby}» вдохновляет тебя каждый день.",
    "С {event}, {name}! В {age} годы особенно ценны близкие люди и любимое дело — {hobby}.",
    "{name}! Желаю на {event} новых побед и ярких моментов рядом с тем, что любишь: {hobby}.",
    "Сердечно поздравляю, {name}! Пусть {event} станет стартом приятных перемен, а {hobby} — источником сил.",
]


def _gender_style(gender: str) -> str:
    if gender == Contact.Gender.FEMALE:
        return "женский, тёплый, уважительный тон"
    if gender == Contact.Gender.MALE:
        return "мужской, дружеский, уважительный тон"
    return "нейтральный дружеский тон"


def _prompt(contact: Contact, event: Event, variation: int) -> str:
    return (
        f"Напиши короткое персональное поздравление на русском языке (2-4 предложения). "
        f"Имя: {contact.full_name}. Пол: {contact.get_gender_display()}. "
        f"Возраст: {contact.age}. Увлечения: {contact.hobbies}. "
        f"Событие: {event.get_event_type_display()} ({event.event_date}). "
        f"Стиль: {_gender_style(contact.gender)}. Вариация #{variation}. "
        f"Без эмодзи, без кавычек вокруг всего текста, без подписи от ИИ."
    )


def _call_llm(prompt: str) -> str | None:
    api_key = settings.OPENAI_API_KEY
    if not api_key:
        return None
    base = settings.OPENAI_BASE_URL.rstrip("/")
    if base.endswith("/v1"):
        url = f"{base}/chat/completions"
    else:
        url = f"{base}/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://127.0.0.1:8000",
        "X-Title": "Congrats System",
    }
    payload = {
        "model": settings.OPENAI_MODEL,
        "messages": [
            {"role": "system", "content": "Ты помощник по написанию коротких поздравлений."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.9,
        "max_tokens": 300,
    }
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=45)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()
    except Exception as exc:
        logger.warning("LLM request failed: %s", exc)
        return None


def _template_text(contact: Contact, event: Event) -> str:
    hobby = contact.hobbies.split(",")[0].strip() or contact.hobbies.strip()
    template = random.choice(TEMPLATES)
    return template.format(
        name=contact.full_name.split()[0],
        age=contact.age,
        hobby=hobby,
        event=event.get_event_type_display().lower(),
    )


def generate_unique_greeting(event: Event, max_attempts: int = 5) -> GreetingDraft:
    contact = event.contact
    last_text = ""
    source = "template"

    for attempt in range(1, max_attempts + 1):
        llm_text = _call_llm(_prompt(contact, event, attempt))
        if llm_text:
            text = llm_text
            source = "llm"
        else:
            text = _template_text(contact, event)
            source = "template"
        last_text = text
        if not is_duplicate(text, contact):
            return GreetingDraft.objects.create(
                event=event,
                text=text,
                normalized_hash=text_hash(text),
                source=source,
                status=GreetingDraft.Status.READY,
            )

    return GreetingDraft.objects.create(
        event=event,
        text=last_text or _template_text(contact, event),
        normalized_hash=text_hash(last_text or ""),
        source=source,
        status=GreetingDraft.Status.REJECTED,
    )
