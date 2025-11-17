from rest_framework import serializers
from .models import Payment
from collects.models import Collect


class PaymentCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания платежа."""
    class Meta:
        model = Payment
        fields = ('collect', 'amount', 'comment')
    
    def validate(self, attrs):
        """Проверка валидности платежа."""
        collect = attrs['collect']
        amount = attrs['amount']
        
        # Проверяем - сбор активен
        if not collect.is_active or collect.is_completed:
            raise serializers.ValidationError(
                'Сбор завершен или неактивен.'
            )
        
        # Проверяем лимит сбора
        if (collect.target_amount and 
            collect.current_amount + amount > collect.target_amount):
            raise serializers.ValidationError(
                'Сумма платежа превышает оставшуюся сумму для сбора.'
            )
        
        return attrs


class PaymentListSerializer(serializers.ModelSerializer):
    """Сериализатор для списка платежей."""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = Payment
        fields = (
            'id', 'user_name', 'amount', 'payment_date', 'comment'
        )
        