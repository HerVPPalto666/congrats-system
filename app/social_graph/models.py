from django.db import models

from contacts.models import Contact


class ContactRelation(models.Model):
    class RelationType(models.TextChoices):
        FRIEND = "friend", "Друг"
        COLLEAGUE = "colleague", "Коллега"
        RELATIVE = "relative", "Родственник"
        ACQUAINTANCE = "acquaintance", "Знакомый"

    from_contact = models.ForeignKey(
        Contact,
        on_delete=models.CASCADE,
        related_name="relations_from",
    )
    to_contact = models.ForeignKey(
        Contact,
        on_delete=models.CASCADE,
        related_name="relations_to",
    )
    relation_type = models.CharField(
        max_length=32,
        choices=RelationType.choices,
        default=RelationType.FRIEND,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("from_contact", "to_contact")
        verbose_name = "Социальная связь"
        verbose_name_plural = "Социальные связи"

    def __str__(self) -> str:
        return f"{self.from_contact} → {self.to_contact} ({self.relation_type})"
