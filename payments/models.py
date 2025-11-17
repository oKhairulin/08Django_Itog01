from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from users.models import User
from collects.models import Collect
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver


class Payment(models.Model):
    """Модель платежа для сбора."""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='Пользователь'
    )
    collect = models.ForeignKey(
        Collect,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='Сбор'
    )
    amount = models.DecimalField(
        'Сумма платежа',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(1)]
    )
    payment_date = models.DateTimeField('Дата и время платежа', auto_now_add=True)
    is_successful = models.BooleanField('Успешный платеж', default=True)
    comment = models.TextField('Комментарий к платежу', blank=True)
    
    class Meta:
        verbose_name = 'Платеж'
        verbose_name_plural = 'Платежи'
        ordering = ['-payment_date']
        indexes = [
            models.Index(fields=['user', 'payment_date']),
            models.Index(fields=['collect', 'payment_date']),
        ]
    
    def __str__(self):
        return f'{self.user.get_full_name()} - {self.amount} руб.'
    
    def save(self, *args, **kwargs):
        """Переопределение save для обновления статистики сбора."""
        is_new = self._state.adding
        super().save(*args, **kwargs)
        
        if is_new and self.is_successful:
            # Временно отключаем Celery
            self.update_collect_stats_sync()
    
    def delete(self, *args, **kwargs):
        """Переопределение delete для обновления статистики сбора."""
        collect_id = self.collect.id
        super().delete(*args, **kwargs)
    
        # Обновляем статистику сбора после удаления платежа
        self.update_collect_stats_sync(collect_id)
    
    def update_collect_stats_sync(self, collect_id=None):
        """Синхронное обновление статистики сбора (без Celery)."""
        from django.core.cache import cache
        
        if collect_id is None:
            collect_id = self.collect.id
            
        try:
            collect = Collect.objects.get(id=collect_id)
            collect.update_collection_stats()
            
            # Очистка кэшей
            cache.delete('active_collects_list')
            cache.delete(f'collect_{collect_id}_payment_feed')
            
        except Collect.DoesNotExist:
            pass

@receiver(post_save, sender=Payment)
def update_collect_on_payment_save(sender, instance, **kwargs):
    """Автоматически обновляет статистику сбора при сохранении платежа."""
    if instance.is_successful:
        instance.collect.update_collection_stats()

@receiver(post_delete, sender=Payment)
def update_collect_on_payment_delete(sender, instance, **kwargs):
    """Автоматически обновляет статистику сбора при удалении платежа."""
    if instance.is_successful:
        instance.collect.update_collection_stats()
        