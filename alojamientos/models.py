from django.db import models
from django.contrib.auth.models import User


class Servicio(models.Model):
    nombre = models.CharField(max_length=50)
    icono = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre


class Alojamiento(models.Model):
    propietario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sus_alojamientos"
    )

    titulo = models.CharField(max_length=200)

    TIPO_CHOICES = [
        ('apartamento', 'Apartamento'),
        ('habitacion', 'Habitación'),
        ('casa', 'Casa Completa'),
        ('patio', 'Patio'),
    ]

    tipo_espacio = models.CharField(
        max_length=50,
        choices=TIPO_CHOICES,
        default='apartamento'
    )

    descripcion = models.TextField()

    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    capacidad = models.PositiveIntegerField(default=1)

    direccion = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    latitud = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True
    )

    longitud = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True
    )

    servicios_incluidos = models.ManyToManyField(
        Servicio,
        blank=True,
        related_name="alojamientos"
    )

    estado_publicacion = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo


class FotosAlojamiento(models.Model):
    alojamiento = models.ForeignKey(
        Alojamiento,
        on_delete=models.CASCADE,
        related_name="sus_fotos"
    )

    imagen = models.ImageField(upload_to="alojamientos/galeria/")
    es_principal = models.BooleanField(default=False)

    def __str__(self):
        return f"Foto de {self.alojamiento.titulo}"