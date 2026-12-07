from django.urls import path

from . import views

app_name = "collections"

urlpatterns = [
    path("", views.CollectionListView.as_view(), name="list"),
    path(
        "create/",
        views.CollectionCreateView.as_view(),
        name="create",
    ),
    path(
        "<int:collection_id>/",
        views.CollectionDetailView.as_view(),
        name="detail",
    ),
    path(
        "<int:collection_id>/edit/",
        views.CollectionUpdateView.as_view(),
        name="edit",
    ),
]
