from django.shortcuts import render

# Create your views here.
from .models import Notificacion

def mis_notificaciones(request):
    notificaciones = Notificacion.objects.filter(usuario=request.user).order_by('-fecha')
    
    return render(request, 'mis_notificaciones.html', {
        'notificaciones': notificaciones
    })