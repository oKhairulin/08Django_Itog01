from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.core.cache import cache
from .models import Payment
from .serializers import PaymentCreateSerializer, PaymentListSerializer
from .tasks import send_payment_success_email


class PaymentCreateView(generics.CreateAPIView):
    """Создание платежа для сбора."""
    serializer_class = PaymentCreateSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        """Создание платежа с отправкой email уведомления."""
        # Сохраняем платеж - статистика сбора обновится авто
        payment = serializer.save(user=self.request.user)
        
        # Очистка кэшей после создания платежа
        cache.delete('active_collects_list')
        cache.delete(f'collect_{payment.collect.id}_payment_feed')
        cache.delete(f'user_{self.request.user.id}_payments')
        
        # Отправка email через Celery
        send_payment_success_email.delay(
            payment.user.email,
            payment.collect.title,
            payment.amount,
            payment.id
        )
        

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_payments_view(request):
    """Платежи текущего пользователя."""
    user = request.user
    cache_key = f'user_{user.id}_payments'
    payments_data = cache.get(cache_key)
    
    if payments_data is None:
        payments = Payment.objects.filter(user=user).select_related('collect')[:50]
        payments_data = PaymentListSerializer(payments, many=True).data
        cache.set(cache_key, payments_data, timeout=300)
    
    return Response(payments_data)
