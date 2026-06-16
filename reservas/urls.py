from django.urls import path
from . import views

urlpatterns = [
    path('alojamiento/<int:alojamiento_id>/reservar/', views.solicitar_reserva, name='crear_reserva'),
    path('mis-reservas/', views.mis_reservas, name='mis_reservas'),
    path('mis-solicitudes/', views.reservas_recibidas, name='reservas_recibidas'),
    path('gestionar-reserva/<int:reserva_id>/<str:accion>/', views.gestionar_reserva, name='gestionar_reserva'),
    path('reserva/<int:reserva_id>/', views.detalle_reserva, name='detalle_reserva'),
]