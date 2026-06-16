from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path("registro/", views.registro, name="registro"),
    path('favoritos/', views.mis_favoritos, name='mis_favoritos'),
    path("atencion-cliente/", views.atencion_cliente, name="atencion_cliente"),
]