from django.urls import path

from .views import GraphPageView, delete_relation, graph_data

app_name = "social_graph"

urlpatterns = [
    path("", GraphPageView.as_view(), name="graph"),
    path("data/", graph_data, name="data"),
    path("relations/<int:pk>/delete/", delete_relation, name="delete_relation"),
]
