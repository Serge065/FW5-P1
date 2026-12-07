from django.urls import path
from . import views

app_name = "exhibits"

urlpatterns = [
    path("", views.exhibits, name="list"),
    path("<int:exhibit_id>/", views.exhibit_detail, name="detail"),
    path("<int:exhibit_id>/edit/", views.exhibit_edit, name="edit"),
    path("search/", views.exhibit_search, name="search"),          # Новый маршрут
    path("statistics/", views.exhibits_statistics, name="statistics"), # Новый маршрут
]