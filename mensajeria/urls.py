from django.urls import path
from . import views

urlpatterns = [
    path("", views.lista_conversaciones, name="lista_conversaciones"),
    path("iniciar/<int:alojamiento_id>/", views.iniciar_conversacion, name="iniciar_conversacion"),
    path("chat/<int:conversacion_id>/", views.ver_conversacion, name="ver_conversacion"),
]