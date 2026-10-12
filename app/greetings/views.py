from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from contacts.models import Event
from greetings.generator import generate_unique_greeting
from greetings.models import GreetingDraft
from mailer.services import queue_greeting, send_dispatch


@login_required
def greeting_hub(request):
    events = (
        Event.objects.filter(contact__owner=request.user)
        .select_related("contact")
        .prefetch_related("greetings")
    )
    drafts = GreetingDraft.objects.filter(event__contact__owner=request.user).select_related(
        "event", "event__contact"
    )[:30]
    return render(
        request,
        "greetings/hub.html",
        {"events": events, "drafts": drafts},
    )


@login_required
def generate_for_event(request, event_id):
    event = get_object_or_404(Event, pk=event_id, contact__owner=request.user)
    draft = generate_unique_greeting(event)
    if draft.status == GreetingDraft.Status.REJECTED:
        messages.warning(
            request,
            "Не удалось получить достаточно уникальный текст. Показан последний вариант.",
        )
    else:
        messages.success(request, "Текст поздравления сгенерирован.")
    return redirect("greetings:preview", pk=draft.pk)


@login_required
def preview(request, pk):
    draft = get_object_or_404(
        GreetingDraft.objects.select_related("event", "event__contact"),
        pk=pk,
        event__contact__owner=request.user,
    )
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "queue":
            dispatch = queue_greeting(draft)
            messages.success(request, "Поздравление поставлено в очередь на отправку.")
            return redirect("mailer:history")
        if action == "send_now":
            dispatch = queue_greeting(draft)
            send_dispatch(dispatch)
            if dispatch.status == "sent":
                messages.success(request, "Письмо отправлено.")
            else:
                messages.error(request, f"Ошибка отправки: {dispatch.last_error}")
            return redirect("mailer:history")
        if action == "regen":
            return redirect("greetings:generate", event_id=draft.event_id)
    return render(request, "greetings/preview.html", {"draft": draft})
