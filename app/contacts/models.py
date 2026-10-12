from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Contact(models.Model):
    class Gender(models.TextChoices):
        MALE = "male", "Мужской"
        FEMALE = "female", "Женский"
        OTHER = "other", "Другой"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="contacts",
    )
    full_name = models.CharField("ФИО", max_length=255)
    gender = models.CharField("Пол", max_length=16, choices=Gender.choices)
    age = models.PositiveSmallIntegerField(
        "Возраст",
        validators=[MinValueValidator(0), MaxValueValidator(120)],
    )
    hobbies = models.TextField("Увлечения")
    email = models.EmailField("E-mail")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["full_name"]
        verbose_name = "Адресат"
        verbose_name_plural = "Адресаты"

    def __str__(self) -> str:
        return f"{self.full_name} <{self.email}>"


class Event(models.Model):
    class EventType(models.TextChoices):
        BIRTHDAY = "birthday", "День рождения"
        ANNIVERSARY = "anniversary", "Юбилей"
        OTHER = "other", "Другое"

    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name="events")
    event_type = models.CharField(
        "Тип события",
        max_length=32,
        choices=EventType.choices,
        default=EventType.BIRTHDAY,
    )
    event_date = models.DateField("Дата события")
    title = models.CharField("Название", max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["event_date"]
        verbose_name = "Событие"
        verbose_name_plural = "События"

    def __str__(self) -> str:
        return f"{self.get_event_type_display()} — {self.contact.full_name} ({self.event_date})"


class ChangeLog(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="change_logs",
    )
    entity = models.CharField(max_length=64)
    entity_id = models.PositiveIntegerField(null=True, blank=True)
    action = models.CharField(max_length=32)
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.action} {self.entity}#{self.entity_id}"
