from django.db import models

from contacts.models import Event


class GreetingDraft(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Черновик"
        READY = "ready", "Готово"
        QUEUED = "queued", "В очереди"
        SENT = "sent", "Отправлено"
        REJECTED = "rejected", "Отклонено"

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="greetings")
    text = models.TextField("Текст поздравления")
    normalized_hash = models.CharField(max_length=64, db_index=True)
    source = models.CharField(max_length=32, default="llm")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Черновик поздравления"
        verbose_name_plural = "Черновики поздравлений"

    def __str__(self) -> str:
        return f"Greeting#{self.pk} for {self.event}"
