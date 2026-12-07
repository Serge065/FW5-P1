from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token

from .views import (
    AuthorViewSet, CollectionViewSet,
    ConditionViewSet, ExhibitViewSet,
)

router = DefaultRouter()
router.register(r'authors', AuthorViewSet, basename='author')
router.register(r'collections', CollectionViewSet, basename='collection')
router.register(r'conditions', ConditionViewSet, basename='condition')
router.register(r'exhibits', ExhibitViewSet, basename='exhibit')

urlpatterns = [
    path('', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
    path('token/', obtain_auth_token, name='api_token_auth'),
]