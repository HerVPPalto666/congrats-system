from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User


class EmailOrUsernameModelBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None:
            username = kwargs.get(User.USERNAME_FIELD)
        if username is None or password is None:
            return None
        user = None
        if "@" in username:
            matches = User.objects.filter(email__iexact=username.strip())
            if matches.count() == 1:
                user = matches.first()
        else:
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                user = None
        if user is None:
            User().set_password(password)
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
