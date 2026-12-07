from django.urls import path

from . import views

app_name = "authors"

urlpatterns = [
    path("", views.AuthorListView.as_view(), name="list"),
    path("create/", views.AuthorCreateView.as_view(), name="create"),
    path(
        "<int:author_id>/",
        views.AuthorDetailView.as_view(),
        name="detail",
    ),
    path(
        "<int:author_id>/edit/",
        views.AuthorUpdateView.as_view(),
        name="edit",
    ),
]
