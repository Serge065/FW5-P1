from django.urls import path

from . import views

app_name = "exhibits"

urlpatterns = [
    path("", views.ExhibitListView.as_view(), name="list"),
    path("create/", views.ExhibitCreateView.as_view(), name="create"),
    path("search/", views.ExhibitSearchView.as_view(), name="search"),
    path(
        "statistics/",
        views.ExhibitStatisticsView.as_view(),
        name="statistics",
    ),
    path(
        "<int:exhibit_id>/",
        views.ExhibitDetailView.as_view(),
        name="detail",
    ),
    path(
        "<int:exhibit_id>/edit/",
        views.ExhibitUpdateView.as_view(),
        name="edit",
    ),
]
