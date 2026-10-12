from django.urls import path

from .views import generate_for_event, greeting_hub, preview

app_name = "greetings"

urlpatterns = [
    path("", greeting_hub, name="hub"),
    path("event/<int:event_id>/generate/", generate_for_event, name="generate"),
    path("<int:pk>/", preview, name="preview"),
]
