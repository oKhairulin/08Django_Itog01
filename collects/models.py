from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver
from users.models import User
import os


class Collect(models.Model):
    """Модель группового денежного сбора."""
    OCCASION_CHOICES = [
        ('birthday', 'День рождения'),
        ('wedding', 'Свадьба'),
        ('housing', 'ЖКХ'),
        ('school', 'Школа'),
        ('project', 'Проект'),
        ('holiday', 'Праздник'),
        ('other', 'Прочее'),
    ]
    
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='collects',
        verbose_name='Автор сбора'
    )
    title = models.CharField('Название сбора', max_length=200)
    occasion = models.CharField(
        'Повод сбора',
        max_length=20,
        choices=OCCASION_CHOICES
    )
    description = models.TextField('Описание сбора')
    target_amount = models.DecimalField(
        'Целевая сумма',
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )
    current_amount = models.DecimalField(
        'Собранная сумма',
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )
    contributors_count = models.PositiveIntegerField(
        'Количество участников',
        default=0
    )
    cover_image = models.ImageField(
        'Обложка сбора',
        upload_to='collects/covers/',
        blank=True,
        null=True
    )
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    end_date = models.DateTimeField(
        'Дата завершения',
        null=True,
        blank=True
    )
    is_active = models.BooleanField('Активный сбор', default=True)
    
    class Meta:
        verbose_name = 'Сбор'
        verbose_name_plural = 'Сборы'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['is_active', 'end_date']),
            models.Index(fields=['author', 'created_at']),
        ]
    
    def __str__(self):
        return f'{self.title} - {self.author.get_full_name()}'
    
    @property
    def is_unlimited(self):
        """Проверяет, является ли сбор бесконечным."""
        return self.target_amount is None
    
    @property
    def is_completed(self):
        """Проверяет, завершен ли сбор."""
        if self.target_amount and self.current_amount >= self.target_amount:
            return True
        if self.end_date and timezone.now() > self.end_date:
            return True
        return False
    
    @property
    def progress_percentage(self):
        """Возвращает процент выполнения сбора."""
        if not self.target_amount or self.target_amount == 0:
            return 0
        return (self.current_amount / self.target_amount) * 100
    
    def update_collection_stats(self):
        """Обновляет статистику сбора на основе платежей."""
        
        from django.db.models import Sum, Count
        stats = self.payments.filter(is_successful=True).aggregate(
            total_amount=Sum('amount'),
            unique_contributors=Count('user', distinct=True)
        )
        
        # Обновляем поля сбора
        self.current_amount = stats['total_amount'] or 0
        self.contributors_count = stats['unique_contributors'] or 0
        self.save(update_fields=['current_amount', 'contributors_count'])


@receiver(post_delete, sender=Collect)
def auto_delete_cover_on_delete(sender, instance, **kwargs):
    """Удаляет обложку при удалении сбора"""
    if instance.cover_image:
        if os.path.isfile(instance.cover_image.path):
            os.remove(instance.cover_image.path)


@receiver(pre_save, sender=Collect)
def auto_delete_cover_on_change(sender, instance, **kwargs):
    """Удаляет старую обложку при обновлении"""
    if not instance.pk:
        return False
    
    try:
        old_cover = Collect.objects.get(pk=instance.pk).cover_image
    except Collect.DoesNotExist:
        return False
    
    new_cover = instance.cover_image
    if old_cover and old_cover != new_cover:
        if os.path.isfile(old_cover.path):
            os.remove(old_cover.path)
            