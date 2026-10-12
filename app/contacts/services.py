from django.contrib.auth.models import AbstractBaseUser

from .models import ChangeLog


def log_change(
    owner: AbstractBaseUser,
    entity: str,
    action: str,
    entity_id: int | None = None,
    details: str = "",
) -> ChangeLog:
    return ChangeLog.objects.create(
        owner=owner,
        entity=entity,
        entity_id=entity_id,
        action=action,
        details=details,
    )
