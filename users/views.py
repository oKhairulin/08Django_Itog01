from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import login, logout
from django.core.cache import cache
from .models import User
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserProfileSerializer
)


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    """Регистрация нового пользователя."""
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        
        # Автоматический вход после регистрации
        login(request, user)
        
        return Response({
            'message': 'Регистрация успешна!',
            'user': UserProfileSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """Вход пользователя в систему."""
    serializer = UserLoginSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        user = serializer.validated_data['user']
        login(request, user)
        
        return Response({
            'message': 'Вход выполнен успешно!',
            'user': UserProfileSerializer(user).data
        })
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """Выход пользователя из системы."""
    logout(request)
    return Response({'message': 'Выход выполнен успешно!'})


class UserProfileView(generics.RetrieveUpdateAPIView):
    """Просмотр и редактирование профиля пользователя."""
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        cache_key = f'user_profile_{self.request.user.id}'
        user_data = cache.get(cache_key)
        
        if user_data is None:
            user_data = self.request.user
            cache.set(cache_key, user_data, timeout=300)
        
        return user_data
    
    def perform_update(self, serializer):
        """Очистка кэша при обновлении профиля."""
        cache_key = f'user_profile_{self.request.user.id}'
        cache.delete(cache_key)
        serializer.save()
        