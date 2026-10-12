from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from contacts.models import Contact, Event
from social_graph.models import ContactRelation


class Command(BaseCommand):
    help = "Create demo user and sample contacts, events, and social links"

    def handle(self, *args, **options):
        User = get_user_model()
        user = User.objects.filter(username="demo").first()
        if user is None:
            user = User.objects.create_user(
                username="demo",
                email="demo@example.com",
                password="demo1234",
            )
            self.stdout.write("Created user demo (demo@example.com).")
        else:
            if not user.email:
                user.email = "demo@example.com"
                user.save(update_fields=["email"])

        if not user.is_staff or not user.is_superuser:
            user.is_staff = True
            user.is_superuser = True
            user.save(update_fields=["is_staff", "is_superuser"])
            self.stdout.write("Granted staff/superuser to demo.")

        if Contact.objects.filter(owner=user).exists():
            self.stdout.write("Demo user already has contacts; skipping seed.")
            return

        today = timezone.localdate()
        samples = [
            {
                "full_name": "Анна Петрова",
                "gender": Contact.Gender.FEMALE,
                "age": 28,
                "hobbies": "Йога, чтение, путешествия",
                "email": "anna.petrova@example.com",
                "birthday": today,
            },
            {
                "full_name": "Иван Сидоров",
                "gender": Contact.Gender.MALE,
                "age": 35,
                "hobbies": "Горные лыжи, фотография",
                "email": "ivan.sidorov@example.com",
                "birthday": today + timedelta(days=14),
            },
            {
                "full_name": "Мария Козлова",
                "gender": Contact.Gender.FEMALE,
                "age": 42,
                "hobbies": "Садоводство, кулинария",
                "email": "maria.kozlova@example.com",
                "birthday": today + timedelta(days=45),
            },
            {
                "full_name": "Дмитрий Волков",
                "gender": Contact.Gender.MALE,
                "age": 31,
                "hobbies": "Настольные игры, программирование",
                "email": "dmitry.volkov@example.com",
                "birthday": today,
            },
            {
                "full_name": "Елена Новикова",
                "gender": Contact.Gender.FEMALE,
                "age": 26,
                "hobbies": "Бег, волонтёрство",
                "email": "elena.novikova@example.com",
                "birthday": today + timedelta(days=90),
            },
        ]

        contacts = []
        for row in samples:
            contact = Contact.objects.create(
                owner=user,
                full_name=row["full_name"],
                gender=row["gender"],
                age=row["age"],
                hobbies=row["hobbies"],
                email=row["email"],
            )
            Event.objects.create(
                contact=contact,
                event_type=Event.EventType.BIRTHDAY,
                event_date=row["birthday"],
                title="День рождения",
            )
            contacts.append(contact)

        anna, ivan, maria, dmitry, elena = contacts
        links = [
            (anna, ivan, ContactRelation.RelationType.FRIEND),
            (ivan, dmitry, ContactRelation.RelationType.COLLEAGUE),
            (dmitry, maria, ContactRelation.RelationType.FRIEND),
            (maria, elena, ContactRelation.RelationType.RELATIVE),
            (elena, anna, ContactRelation.RelationType.ACQUAINTANCE),
            (anna, maria, ContactRelation.RelationType.FRIEND),
        ]
        for from_c, to_c, rel in links:
            ContactRelation.objects.get_or_create(
                from_contact=from_c,
                to_contact=to_c,
                defaults={"relation_type": rel},
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(contacts)} contacts, birthdays, and {len(links)} relations for demo."
            )
        )
