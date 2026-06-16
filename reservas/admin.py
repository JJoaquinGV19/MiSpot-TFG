from django.contrib import admin
from .models import Reserva, Valoracion  # Importa tus modelos

# Registro básico
admin.site.register(Reserva)
admin.site.register(Valoracion)
