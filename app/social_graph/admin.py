from django.contrib import admin

from social_graph.models import ContactRelation


@admin.register(ContactRelation)
class ContactRelationAdmin(admin.ModelAdmin):
    list_display = ("from_contact", "to_contact", "relation_type", "created_at")
    list_filter = ("relation_type",)
