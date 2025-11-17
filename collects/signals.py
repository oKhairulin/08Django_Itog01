from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver
import os
from .models import Collect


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
            