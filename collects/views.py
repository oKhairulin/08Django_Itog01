from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.core.cache import cache
from django.db.models import Q
from .models import Collect
from .serializers import (
    CollectCreateSerializer,
    CollectListSerializer,
    CollectDetailSerializer
)
from .tasks import send_collect_created_email


class CollectListView(generics.ListAPIView):
    """Список актуальных сборов с пагинацией и кэшированием."""
    serializer_class = CollectListSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Получение кэшированного списка активных сборов."""
        cache_key = 'active_collects_list'
        collects = cache.get(cache_key)
        
        if collects is None:
            collects = Collect.objects.filter(
                is_active=True,
            ).filter(
                Q(end_date__isnull=True) | Q(end_date__gt=timezone.now())
            ).select_related('author').prefetch_related('payments')[:100]
            
            cache.set(cache_key, collects, timeout=300)
        
        return collects


class CollectDetailView(generics.RetrieveAPIView):
    """Детальная информация о сборе с кэшированием."""
    serializer_class = CollectDetailSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Collect.objects.filter(is_active=True).select_related('author')


class CollectCreateView(generics.CreateAPIView):
    """Создание нового сбора."""
    serializer_class = CollectCreateSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        """Создание сбора с отправкой email уведомления."""
        collect = serializer.save(author=self.request.user)
        
        # Очистка кэша списка сборов
        cache.delete('active_collects_list')
        
        # Отправка email через Celery
        send_collect_created_email.delay(
            collect.author.email,
            collect.title,
            collect.id
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_collects_view(request):
    """Сборы текущего пользователя."""
    user = request.user
    cache_key = f'user_{user.id}_collects'
    collects_data = cache.get(cache_key)
    
    if collects_data is None:
        collects = Collect.objects.filter(author=user).select_related('author')
        collects_data = CollectListSerializer(collects, many=True).data
        cache.set(cache_key, collects_data, timeout=300)
    
    return Response(collects_data)
