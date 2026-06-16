from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect

from alojamientos.models import Alojamiento
from .models import Conversacion, Mensaje
from .forms import MensajeForm

def ordenar_usuarios(u1, u2):
    return (u1, u2) if u1.id < u2.id else (u2, u1)

@login_required
def lista_conversaciones(request):
    conversaciones = Conversacion.objects.filter(
        Q(usuario1=request.user) | Q(usuario2=request.user)
    ).select_related("usuario1", "usuario2", "alojamiento").order_by("-creada_en")

    return render(request, "lista_conversaciones.html", {
        "conversaciones": conversaciones
    })

@login_required
def iniciar_conversacion(request, alojamiento_id):
    alojamiento = get_object_or_404(Alojamiento, id=alojamiento_id)
    anfitrion = alojamiento.propietario
    visitante = request.user

    if visitante == anfitrion:
        return redirect("detalle_alojamiento", id=alojamiento.id)

    usuario1, usuario2 = ordenar_usuarios(visitante, anfitrion)

    conversacion, created = Conversacion.objects.get_or_create(
        usuario1=usuario1,
        usuario2=usuario2,
        alojamiento=alojamiento
    )

    return redirect("ver_conversacion", conversacion_id=conversacion.id)

@login_required
def ver_conversacion(request, conversacion_id):
    conversacion = get_object_or_404(
        Conversacion.objects.select_related("usuario1", "usuario2", "alojamiento"),
        id=conversacion_id
    )

    # Seguridad: solo participantes pueden ver el chat
    if request.user != conversacion.usuario1 and request.user != conversacion.usuario2:
        return redirect("lista_conversaciones")

    # Marcar mensajes como leídos
    # conversacion.mensajes.filter(leido=False).exclude(emisor=request.user).update(leido=True)

    if request.method == "POST":
        form = MensajeForm(request.POST)
        if form.is_valid():
            mensaje = form.save(commit=False)
            mensaje.conversacion = conversacion
            mensaje.emisor = request.user
            mensaje.save()
            return redirect("ver_conversacion", conversacion_id=conversacion.id)
    else:
        form = MensajeForm()

    mensajes = conversacion.mensajes.select_related("emisor").all().order_by('fecha_hora')

    return render(request, "conversacion.html", {
        "conversacion": conversacion,
        "mensajes": mensajes,
        "form": form,
        "otro_usuario": conversacion.otro_usuario(request.user),
    })
