from django.db import models

from greetings.models import GreetingDraft


class EmailDispatch(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Ожидает"
        SENT = "sent", "Отправлено"
        ERROR = "error", "Ошибка отправки"

    greeting = models.ForeignKey(
        GreetingDraft,
        on_delete=models.CASCADE,
        related_name="dispatches",
    )
    to_email = models.EmailField()
    subject = models.CharField(max_length=255)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.PENDING,
    )
    attempts = models.PositiveSmallIntegerField(default=0)
    last_error = models.TextField(blank=True)
    scheduled_for = models.DateField()
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Отправка письма"
        verbose_name_plural = "История отправок"

    def __str__(self) -> str:
        return f"{self.to_email} [{self.status}]"
