from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from . import search
from .models import Product


@receiver(post_save, sender=Product)
def product_saved(sender, instance, **kwargs):
    search.index_product(instance)


@receiver(post_delete, sender=Product)
def product_deleted(sender, instance, **kwargs):
    search.delete_product(instance.pk)
