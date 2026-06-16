from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError, ObjectDoesNotExist
from alojamientos.models import Alojamiento

class Conversacion(models.Model):
    usuario1 = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="conversaciones_iniciadas"
    )
    usuario2 = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="conversaciones_recibidas"
    )
    alojamiento = models.ForeignKey(
        Alojamiento,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="conversaciones"
    )
    creada_en = models.DateTimeField(auto_now_add=True)

    def otro_usuario(self, usuario_actual):
        """Devuelve el participante que no es el usuario_actual"""
        return self.usuario2 if self.usuario1 == usuario_actual else self.usuario1

    def clean(self):
        if self.usuario1 == self.usuario2:
            raise ValidationError("Una conversación no puede ser con uno mismo.")

    def save(self, *args, **kwargs):
        # Asegura orden consistente de usuarios por ID
        if self.usuario1_id and self.usuario2_id and self.usuario1_id > self.usuario2_id:
            self.usuario1, self.usuario2 = self.usuario2, self.usuario1
        self.full_clean() # Ejecuta clean() antes de guardar
        super().save(*args, **kwargs)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["usuario1", "usuario2", "alojamiento"],
                name="unique_conversacion_usuarios_alojamiento"
            )
        ]
    @property
    def ultimo_mensaje(self):
        return self.mensajes.order_by('-fecha_hora').first()

    def __str__(self):
        return f"Conversación entre {self.usuario1.username} y {self.usuario2.username}"


class Mensaje(models.Model):
    conversacion = models.ForeignKey(
        Conversacion,
        on_delete=models.CASCADE,
        related_name="mensajes"
    )
    emisor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="mensajes_enviados"
    )
    contenido = models.TextField()
    fecha_hora = models.DateTimeField(auto_now_add=True)
    leido = models.BooleanField(default=False)

    def clean(self):
        # Evita el error 'RelatedObjectDoesNotExist' si el emisor aún no está asignado
        try:
            if self.emisor_id and self.conversacion_id:
                participantes = [self.conversacion.usuario1_id, self.conversacion.usuario2_id]
                if self.emisor_id not in participantes:
                    raise ValidationError("El emisor no pertenece a esta conversación.")
        except (ObjectDoesNotExist, AttributeError):
            pass

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Mensaje de {self.emisor.username}"
