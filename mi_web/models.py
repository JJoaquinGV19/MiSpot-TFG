from django.db import migrations, models
from django.contrib.auth.models import User
from phonenumber_field.modelfields import PhoneNumberField
from datetime import date

# Create your models here.
class Usuario(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nombre = models.CharField(max_length=100, default="")
    apellidos = models.CharField(max_length=100, default="")
    telefono = PhoneNumberField(blank=True)
    biografia = models.TextField(default="")
    foto_perfil = models.ImageField(upload_to="perfil/", blank=True, null=True)
    fecha_registro = models.DateField(default=date.today)
    valoracion_media = models.DecimalField(max_digits=8, decimal_places=2, default="0.00")
    favoritos = models.ManyToManyField(
        'alojamientos.Alojamiento',
        blank=True,
        related_name="usuarios_que_lo_favoritan"
    )
    
    def __str__(self):
        return self.user.username
    
    def getfullname(self):
        return f"{self.nombre} {self.apellidos}"