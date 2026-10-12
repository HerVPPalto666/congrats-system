from django import forms

from contacts.models import Contact
from social_graph.models import ContactRelation


class RelationForm(forms.ModelForm):
    class Meta:
        model = ContactRelation
        fields = ["from_contact", "to_contact", "relation_type"]
        widgets = {
            "from_contact": forms.Select(attrs={"class": "input"}),
            "to_contact": forms.Select(attrs={"class": "input"}),
            "relation_type": forms.Select(attrs={"class": "input"}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        qs = Contact.objects.filter(owner=user)
        self.fields["from_contact"].queryset = qs
        self.fields["to_contact"].queryset = qs

    def clean(self):
        cleaned = super().clean()
        a = cleaned.get("from_contact")
        b = cleaned.get("to_contact")
        if a and b and a.pk == b.pk:
            raise forms.ValidationError("Нельзя связать контакт сам с собой.")
        return cleaned
