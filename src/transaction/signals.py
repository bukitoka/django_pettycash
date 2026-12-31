from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from core.templatetags.pettycash import rupiah

from .models import PettyCashTransaction


@receiver(post_save, sender=PettyCashTransaction)
def notify_users(sender, instance, created, raw=False, **kwargs):
    if not created or raw:  # raw: fixtures being loaded
        return

    event = {
        "type": "notify",
        "message": "New transaction has been added",
        "detail": f"{instance.get_type_display()} {rupiah(instance.amount)}: "
        f"{instance.description}",
    }

    def send():
        async_to_sync(get_channel_layer().group_send)("notifications", event)

    # robust: an unreachable channel layer is logged, it does not fail the save.
    transaction.on_commit(send, robust=True)
