from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views import View

from contacts.models import Contact
from social_graph.forms import RelationForm
from social_graph.models import ContactRelation


class GraphPageView(LoginRequiredMixin, View):
    template_name = "social_graph/graph.html"

    def get(self, request):
        form = RelationForm(user=request.user)
        relations = ContactRelation.objects.filter(
            Q(from_contact__owner=request.user) | Q(to_contact__owner=request.user)
        ).select_related("from_contact", "to_contact")
        contacts_exist = Contact.objects.filter(owner=request.user).exists()
        return render(
            request,
            self.template_name,
            {
                "form": form,
                "relations": relations,
                "contacts_exist": contacts_exist,
            },
        )

    def post(self, request):
        form = RelationForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Связь добавлена.")
            return redirect("social_graph:graph")
        relations = ContactRelation.objects.filter(
            Q(from_contact__owner=request.user) | Q(to_contact__owner=request.user)
        ).select_related("from_contact", "to_contact")
        return render(
            request,
            self.template_name,
            {
                "form": form,
                "relations": relations,
                "contacts_exist": True,
            },
        )


@login_required
def graph_data(request):
    contacts = list(Contact.objects.filter(owner=request.user))
    if not contacts:
        return JsonResponse(
            {
                "nodes": [],
                "edges": [],
                "empty": True,
                "message": "Контакты или социальные связи не найдены",
            }
        )

    nodes = [
        {
            "id": c.id,
            "label": c.full_name,
            "title": f"{c.get_gender_display()}, {c.age} лет\n{c.hobbies}",
        }
        for c in contacts
    ]
    contact_ids = {c.id for c in contacts}
    relations = ContactRelation.objects.filter(
        from_contact_id__in=contact_ids,
        to_contact_id__in=contact_ids,
    )
    edges = [
        {
            "from": r.from_contact_id,
            "to": r.to_contact_id,
            "label": r.get_relation_type_display(),
        }
        for r in relations
    ]
    return JsonResponse({"nodes": nodes, "edges": edges, "empty": len(edges) == 0 and len(nodes) == 0})


@login_required
def delete_relation(request, pk):
    relation = ContactRelation.objects.filter(
        Q(from_contact__owner=request.user) | Q(to_contact__owner=request.user),
        pk=pk,
    ).first()
    if relation:
        relation.delete()
        messages.success(request, "Связь удалена.")
    return redirect("social_graph:graph")
