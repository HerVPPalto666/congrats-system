from django.contrib import admin

from greetings.models import GreetingDraft


@admin.register(GreetingDraft)
class GreetingDraftAdmin(admin.ModelAdmin):
    list_display = ("id", "event", "status", "source", "created_at")
    list_filter = ("status", "source")
    search_fields = ("text", "event__contact__full_name")
