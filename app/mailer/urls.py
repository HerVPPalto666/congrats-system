from django.urls import path

from .views import history, retry_dispatch, run_due

app_name = "mailer"

urlpatterns = [
    path("", history, name="history"),
    path("<int:pk>/retry/", retry_dispatch, name="retry"),
    path("run-due/", run_due, name="run_due"),
]
