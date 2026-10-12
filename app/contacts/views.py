from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from contacts.forms import ContactForm, EventFormSet
from contacts.models import Contact
from contacts.services import log_change


class ContactListView(LoginRequiredMixin, ListView):
    model = Contact
    template_name = "contacts/list.html"
    context_object_name = "contacts"

    def get_queryset(self):
        return Contact.objects.filter(owner=self.request.user).prefetch_related("events")


class ContactCreateView(LoginRequiredMixin, CreateView):
    model = Contact
    form_class = ContactForm
    template_name = "contacts/form.html"
    success_url = reverse_lazy("contacts:list")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.POST:
            ctx["event_formset"] = EventFormSet(self.request.POST)
        else:
            ctx["event_formset"] = EventFormSet()
        ctx["title"] = "Добавить адресата"
        return ctx

    def form_valid(self, form):
        ctx = self.get_context_data()
        event_formset = ctx["event_formset"]
        form.instance.owner = self.request.user
        if not event_formset.is_valid():
            return self.form_invalid(form)
        self.object = form.save()
        event_formset.instance = self.object
        event_formset.save()
        log_change(
            self.request.user,
            "Contact",
            "create",
            self.object.pk,
            f"Создан контакт {self.object.full_name}",
        )
        messages.success(self.request, "Профиль адресата сохранён.")
        return redirect(self.success_url)


class ContactUpdateView(LoginRequiredMixin, UpdateView):
    model = Contact
    form_class = ContactForm
    template_name = "contacts/form.html"
    success_url = reverse_lazy("contacts:list")

    def get_queryset(self):
        return Contact.objects.filter(owner=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.POST:
            ctx["event_formset"] = EventFormSet(self.request.POST, instance=self.object)
        else:
            ctx["event_formset"] = EventFormSet(instance=self.object)
        ctx["title"] = "Редактировать адресата"
        return ctx

    def form_valid(self, form):
        ctx = self.get_context_data()
        event_formset = ctx["event_formset"]
        if not event_formset.is_valid():
            return self.form_invalid(form)
        self.object = form.save()
        event_formset.instance = self.object
        event_formset.save()
        log_change(
            self.request.user,
            "Contact",
            "update",
            self.object.pk,
            f"Обновлён контакт {self.object.full_name}",
        )
        messages.success(self.request, "Изменения сохранены.")
        return redirect(self.success_url)


class ContactDeleteView(LoginRequiredMixin, DeleteView):
    model = Contact
    template_name = "contacts/confirm_delete.html"
    success_url = reverse_lazy("contacts:list")

    def get_queryset(self):
        return Contact.objects.filter(owner=self.request.user)

    def form_valid(self, form):
        contact = self.get_object()
        log_change(
            self.request.user,
            "Contact",
            "delete",
            contact.pk,
            f"Удалён контакт {contact.full_name}",
        )
        messages.success(self.request, "Адресат удалён.")
        return super().form_valid(form)
