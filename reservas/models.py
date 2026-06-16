from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from alojamientos.models import Alojamiento


class Reserva(models.Model):
    ESTADOS_RESERVA = [
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
        ('cancelada', 'Cancelada'),
        ('finalizada', 'Finalizada'),
    ]

    alojamiento = models.ForeignKey(
        Alojamiento,
        on_delete=models.CASCADE,
        related_name="reservas"
    )

    propietario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="reservas_anfitrion"
    )

    viajero = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="mis_reservas"
    )

    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    fecha_creacion = models.DateField(auto_now_add=True)
    precio_total = models.FloatField()

    estado_reserva = models.CharField(
        max_length=20,
        choices=ESTADOS_RESERVA,
        default='pendiente'
    )

    def __str__(self):
        return f"Reserva {self.id} - {self.alojamiento.titulo}"


class Valoracion(models.Model):
    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="valoraciones_hechas"
    )

    alojamiento = models.ForeignKey(
        Alojamiento,
        on_delete=models.CASCADE,
        related_name="valoraciones"
    )

    reserva = models.OneToOneField(
        Reserva,
        on_delete=models.CASCADE,
        related_name="valoracion"
    )

    puntuacion = models.FloatField(
        validators=[
            MinValueValidator(0.0),
            MaxValueValidator(5.0)
        ]
    )

    comentario = models.TextField()
    fecha_valoracion = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Puntuación {self.puntuacion} de {self.usuario.username}"