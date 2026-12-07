from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django.db.models import Count, Sum

from authors.models import Author
from colections.models import Collection
from exhibits.models import Exhibit, Condition
from .serializers import (
    AuthorSerializer, CollectionSerializer,
    ConditionSerializer, ExhibitSerializer,
)


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'lastname']
    ordering_fields = ['lastname', 'name']
    ordering = ['lastname', 'name']

    @action(detail=True, methods=['get'])
    def exhibits(self, request, pk=None):
        author = self.get_object()
        serializer = ExhibitSerializer(author.exhibits.all(), many=True)
        return Response(serializer.data)


class CollectionViewSet(viewsets.ModelViewSet):
    queryset = Collection.objects.all()
    serializer_class = CollectionSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name']
    ordering = ['name']

    @action(detail=True, methods=['get'])
    def exhibits(self, request, pk=None):
        collection = self.get_object()
        serializer = ExhibitSerializer(collection.exhibits.all(), many=True)
        return Response(serializer.data)


class ConditionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Condition.objects.all()
    serializer_class = ConditionSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class ExhibitViewSet(viewsets.ModelViewSet):
    queryset = Exhibit.objects.select_related('author', 'collection', 'condition')
    serializer_class = ExhibitSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'author__name', 'author__lastname', 'collection__name']
    ordering_fields = ['year', 'price', 'name']
    ordering = ['-year', 'name']

    def get_queryset(self):
        qs = super().get_queryset()
        author_id = self.request.query_params.get('author')
        collection_id = self.request.query_params.get('collection')
        condition_id = self.request.query_params.get('condition')
        available = self.request.query_params.get('is_available')

        if author_id:
            qs = qs.filter(author_id=author_id)
        if collection_id:
            qs = qs.filter(collection_id=collection_id)
        if condition_id:
            qs = qs.filter(condition_id=condition_id)
        if available is not None:
            qs = qs.filter(is_available=available.lower() == 'true')
        return qs

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Статистика по коллекциям и состояниям."""
        by_collection = (
            Collection.objects
            .annotate(exhibits_count=Count('exhibits'), total_price=Sum('exhibits__price'))
            .values('id', 'name', 'exhibits_count', 'total_price')
        )
        by_condition = (
            Condition.objects
            .annotate(exhibits_count=Count('exhibits'))
            .values('id', 'label', 'exhibits_count')
        )
        return Response({
            'total_exhibits': Exhibit.objects.count(),
            'total_price': Exhibit.objects.aggregate(total=Sum('price'))['total'] or 0,
            'by_collection': list(by_collection),
            'by_condition': list(by_condition),
        })