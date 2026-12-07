from rest_framework import serializers
from authors.models import Author
from colections.models import Collection
from exhibits.models import Exhibit, Condition


class AuthorSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    exhibits_count = serializers.IntegerField(source='exhibits.count', read_only=True)

    class Meta:
        model = Author
        fields = ('id', 'name', 'lastname', 'full_name', 'exhibits_count')

    def get_full_name(self, obj):
        return obj.get_full_name()

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError("Имя не может быть пустым.")
        return value.strip()


class CollectionSerializer(serializers.ModelSerializer):
    exhibits_count = serializers.IntegerField(source='exhibits.count', read_only=True)

    class Meta:
        model = Collection
        fields = ('id', 'name', 'description', 'exhibits_count')

    def validate_name(self, value):
        if Collection.objects.filter(name__iexact=value).exclude(
            pk=self.instance.pk if self.instance else None
        ).exists():
            raise serializers.ValidationError("Коллекция с таким названием уже существует.")
        return value


class ConditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Condition
        fields = ('id', 'code', 'label', 'needs_restoration', 'needs_check')


class ExhibitSerializer(serializers.ModelSerializer):
    author_detail = AuthorSerializer(source='author', read_only=True)
    collection_detail = CollectionSerializer(source='collection', read_only=True)
    condition_detail = ConditionSerializer(source='condition', read_only=True)
    status = serializers.SerializerMethodField()

    class Meta:
        model = Exhibit
        fields = (
            'id', 'name', 'author', 'author_detail',
            'collection', 'collection_detail',
            'condition', 'condition_detail',
            'year', 'price', 'is_available', 'status',
        )

    def get_status(self, obj):
        return obj.get_status()

    def validate_year(self, value):
        from datetime import datetime
        if value < 0 or value > datetime.now().year:
            raise serializers.ValidationError("Год создания должен быть в диапазоне 0..текущий год.")
        return value

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Стоимость не может быть отрицательной.")
        return value