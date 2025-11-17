from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone
from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver
import os


class UserManager(BaseUserManager):
    """Кастомный менеджер для модели User, где email является уникальным идентификатором."""
    def create_user(self, email, password=None, **extra_fields):
        """Создает и возвращает пользователя с email и паролем."""
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Создает и возвращает суперпользователя с email и паролем."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Модель пользователя системы ДоброПлюс."""
    username = None
    email = models.EmailField(
        'Email адрес',
        unique=True,
        error_messages={
            'unique': 'Пользователь с таким email уже существует.'
        }
    )
    
    # Основные поля
    last_name = models.CharField('Фамилия', max_length=150)
    first_name = models.CharField('Имя', max_length=150)
    patronymic = models.CharField('Отчество', max_length=150, blank=True, null=True)
    registration_date = models.DateTimeField('Дата регистрации', default=timezone.now)
    phone_number = models.CharField('Номер телефона', max_length=20)
    avatar = models.ImageField(
        'Аватар пользователя',
        upload_to='users/avatars/',
        blank=True,
        null=True
    )
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'phone_number']
    
    objects = UserManager()
    
    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['-registration_date']
    
    def __str__(self):
        if self.patronymic:
            return f'{self.last_name} {self.first_name} {self.patronymic}'
        return f'{self.last_name} {self.first_name}'
    
    def get_full_name(self):
        """Возвращает полное имя пользователя с отчеством при наличии."""
        full_name = f'{self.last_name} {self.first_name}'
        if self.patronymic:
            full_name += f' {self.patronymic}'
        return full_name


class AdminProfile(models.Model):
    """Профиль администратора системы. Связан один-к-одному с моделью User."""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='admin_profile',
        verbose_name='Пользователь'
    )
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Профиль администратора'
        verbose_name_plural = 'Профили администраторов'
    
    def __str__(self):
        return f'Администратор: {self.user.get_full_name()}'


@receiver(post_delete, sender=User)
def auto_delete_avatar_on_delete(sender, instance, **kwargs):
    """Удаляет аватар при удалении пользователя"""
    if instance.avatar:
        if os.path.isfile(instance.avatar.path):
            os.remove(instance.avatar.path)


@receiver(pre_save, sender=User)
def auto_delete_avatar_on_change(sender, instance, **kwargs):
    """Удаляет старый аватар при обновлении"""
    if not instance.pk:
        return False
    
    try:
        old_avatar = User.objects.get(pk=instance.pk).avatar
    except User.DoesNotExist:
        return False
    
    new_avatar = instance.avatar
    if old_avatar and old_avatar != new_avatar:
        if os.path.isfile(old_avatar.path):
            os.remove(old_avatar.path)
            