from django import forms
from django.forms import inlineformset_factory

from .models import Contact, Event


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ["full_name", "gender", "age", "hobbies", "email"]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "input"}),
            "gender": forms.Select(attrs={"class": "input"}),
            "age": forms.NumberInput(attrs={"class": "input", "min": 0, "max": 120}),
            "hobbies": forms.Textarea(attrs={"class": "input", "rows": 3}),
            "email": forms.EmailInput(attrs={"class": "input"}),
        }

    def clean_age(self):
        age = self.cleaned_data["age"]
        if age < 0 or age > 120:
            raise forms.ValidationError("Возраст должен быть в диапазоне 0–120 лет.")
        return age

    def clean_full_name(self):
        value = self.cleaned_data["full_name"].strip()
        if not value:
            raise forms.ValidationError("ФИО обязательно.")
        return value

    def clean_hobbies(self):
        value = self.cleaned_data["hobbies"].strip()
        if not value:
            raise forms.ValidationError("Укажите увлечения.")
        return value


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["event_type", "event_date", "title"]
        widgets = {
            "event_type": forms.Select(attrs={"class": "input"}),
            "event_date": forms.DateInput(attrs={"class": "input", "type": "date"}),
            "title": forms.TextInput(attrs={"class": "input"}),
        }


EventFormSet = inlineformset_factory(
    Contact,
    Event,
    form=EventForm,
    extra=1,
    can_delete=True,
)
