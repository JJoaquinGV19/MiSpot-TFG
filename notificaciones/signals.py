from django.db.models.signals import post_save
from django.dispatch import receiver

from reservas.models import Reserva
from .services import (
    notificar_reserva_creada,
    notificar_reserva_confirmada
)

@receiver(post_save, sender=Reserva)
def manejar_reserva(sender, instance, created, **kwargs):

    if created:
        notificar_reserva_creada(instance)

    elif instance.estado_reserva == "confirmada":
        notificar_reserva_confirmada(instance)