from django.contrib import admin

from mailer.models import EmailDispatch


@admin.register(EmailDispatch)
class EmailDispatchAdmin(admin.ModelAdmin):
    list_display = ("to_email", "subject", "status", "scheduled_for", "sent_at", "attempts")
    list_filter = ("status", "scheduled_for")
    search_fields = ("to_email", "subject")
