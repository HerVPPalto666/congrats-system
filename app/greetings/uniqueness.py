from __future__ import annotations

import hashlib
import re
from difflib import SequenceMatcher

from django.db.models import Q

from contacts.models import Contact
from greetings.models import GreetingDraft
from social_graph.models import ContactRelation


def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\sа-яё]", "", text, flags=re.IGNORECASE)
    return text


def text_hash(text: str) -> str:
    return hashlib.sha256(normalize_text(text).encode("utf-8")).hexdigest()


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, normalize_text(a), normalize_text(b)).ratio()


def social_circle_contact_ids(contact: Contact) -> set[int]:
    ids = {contact.id}
    relations = ContactRelation.objects.filter(
        Q(from_contact=contact) | Q(to_contact=contact)
    ).values_list("from_contact_id", "to_contact_id")
    for from_id, to_id in relations:
        ids.add(from_id)
        ids.add(to_id)
    return ids


def existing_texts_in_circle(contact: Contact) -> list[str]:
    circle_ids = social_circle_contact_ids(contact)
    qs = GreetingDraft.objects.filter(
        event__contact_id__in=circle_ids,
        status__in=[
            GreetingDraft.Status.DRAFT,
            GreetingDraft.Status.READY,
            GreetingDraft.Status.QUEUED,
            GreetingDraft.Status.SENT,
        ],
    ).values_list("text", flat=True)
    return list(qs)


def is_duplicate(text: str, contact: Contact, threshold: float = 0.86) -> bool:
    candidates = existing_texts_in_circle(contact)
    norm_hash = text_hash(text)
    for other in candidates:
        if text_hash(other) == norm_hash:
            return True
        if similarity(text, other) >= threshold:
            return True
    return False
