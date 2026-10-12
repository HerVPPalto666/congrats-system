from django.contrib import admin

from contacts.models import ChangeLog, Contact, Event


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "gender", "age", "owner")
    list_filter = ("gender", "owner")
    search_fields = ("full_name", "email")


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("contact", "event_type", "event_date", "title")
    list_filter = ("event_type", "event_date")
    search_fields = ("contact__full_name", "title")


@admin.register(ChangeLog)
class ChangeLogAdmin(admin.ModelAdmin):
    list_display = ("action", "entity", "entity_id", "owner", "created_at")
    list_filter = ("entity", "action")
    search_fields = ("entity", "details")
