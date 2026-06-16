from django.urls import path
from . import views

urlpatterns = [
    path('regalojamiento/', views.regalojamiento, name='regalojamiento'),
    path("alojamiento/<int:id>/", views.detalle_alojamiento, name="detalle_alojamiento"),
    path("editar/<int:id>/", views.editar_alojamiento, name="editar_alojamiento"),
    path('favorito/<int:alojamiento_id>/', views.toggle_favorito, name='toggle_favorito'),
    path('eliminar/<int:alojamiento_id>/', views.eliminar_alojamiento, name="eliminar_alojamiento"),
]