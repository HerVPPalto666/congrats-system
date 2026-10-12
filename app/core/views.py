from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from contacts.models import Contact, Event
from mailer.models import EmailDispatch


class HomeView(TemplateView):
    template_name = "core/home.html"


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "core/dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        contacts_qs = Contact.objects.filter(owner=user)
        ctx["contacts_count"] = contacts_qs.count()
        ctx["events_count"] = Event.objects.filter(contact__owner=user).count()
        ctx["pending_mails"] = EmailDispatch.objects.filter(
            greeting__event__contact__owner=user,
            status=EmailDispatch.Status.PENDING,
        ).count()
        ctx["recent_contacts"] = contacts_qs.order_by("-created_at")[:5]
        ctx["recent_dispatches"] = (
            EmailDispatch.objects.filter(greeting__event__contact__owner=user)
            .select_related("greeting", "greeting__event", "greeting__event__contact")
            .order_by("-created_at")[:5]
        )
        return ctx
