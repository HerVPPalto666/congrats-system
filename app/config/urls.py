from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("accounts/", include("accounts.urls")),
    path("contacts/", include("contacts.urls")),
    path("graph/", include("social_graph.urls")),
    path("greetings/", include("greetings.urls")),
    path("mailer/", include("mailer.urls")),
]
