from rest_framework import serializers
from django.core.cache import cache
from .models import Collect
from payments.models import Payment
from payments.serializers import PaymentListSerializer


class CollectCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания сбора."""
    class Meta:
        model = Collect
        fields = (
            'title', 'occasion', 'description', 'target_amount',
            'cover_image', 'end_date'
        )
    
    def validate_end_date(self, value):
        """Проверка даты завершения сбора."""
        from django.utils import timezone
        if value and value <= timezone.now():
            raise serializers.ValidationError(
                'Дата завершения должна быть в будущем.'
            )
        return value


class CollectListSerializer(serializers.ModelSerializer):
    """Сериализатор для списка сборов с кэшированием."""
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    progress_percentage = serializers.FloatField(read_only=True)
    is_completed = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Collect
        fields = (
            'id', 'title', 'occasion', 'author_name', 'current_amount',
            'target_amount', 'contributors_count', 'cover_image',
            'progress_percentage', 'is_completed', 'created_at', 'end_date'
        )


class CollectDetailSerializer(serializers.ModelSerializer):
    """Сериализатор для детальной информации о сборе."""
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    progress_percentage = serializers.FloatField(read_only=True)
    is_completed = serializers.BooleanField(read_only=True)
    payment_feed = serializers.SerializerMethodField()
    
    class Meta:
        model = Collect
        fields = (
            'id', 'title', 'occasion', 'description', 'author', 'author_name',
            'target_amount', 'current_amount', 'contributors_count',
            'cover_image', 'progress_percentage', 'is_completed',
            'created_at', 'end_date', 'payment_feed'
        )
    
    def get_payment_feed(self, obj):
        """Получение ленты платежей с кэшированием."""
        cache_key = f'collect_{obj.id}_payment_feed'
        payment_feed = cache.get(cache_key)
        
        if payment_feed is None:
            payments = obj.payments.filter(is_successful=True).select_related('user')[:50]
            payment_feed = PaymentListSerializer(payments, many=True).data
            cache.set(cache_key, payment_feed, timeout=300)
        
        return payment_feed
    