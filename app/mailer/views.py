from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from mailer.models import EmailDispatch
from mailer.services import send_dispatch, send_due_dispatches


@login_required
def history(request):
    items = (
        EmailDispatch.objects.filter(greeting__event__contact__owner=request.user)
        .select_related("greeting", "greeting__event", "greeting__event__contact")
    )
    return render(request, "mailer/history.html", {"items": items})


@login_required
def retry_dispatch(request, pk):
    dispatch = get_object_or_404(
        EmailDispatch,
        pk=pk,
        greeting__event__contact__owner=request.user,
    )
    dispatch.attempts = 0
    dispatch.status = EmailDispatch.Status.PENDING
    dispatch.last_error = ""
    dispatch.save()
    send_dispatch(dispatch)
    if dispatch.status == EmailDispatch.Status.SENT:
        messages.success(request, "Повторная отправка успешна.")
    else:
        messages.error(request, f"Повтор не удался: {dispatch.last_error}")
    return redirect("mailer:history")


@login_required
def run_due(request):
    count = send_due_dispatches()
    messages.info(request, f"Обработано успешных отправок: {count}")
    return redirect("mailer:history")
