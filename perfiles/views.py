from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Avg, Count

from mi_web.models import Usuario
from alojamientos.models import Alojamiento
from .forms import EditarPerfilForm


def perfil(request, username):
    usuario_concreto = get_object_or_404(Usuario, user__username=username)

    alojamientos_del_perfil = Alojamiento.objects.filter(
        propietario=usuario_concreto.user
    )

    datos_valoraciones = alojamientos_del_perfil.aggregate(
        media=Avg("valoraciones__puntuacion"),
        total=Count("valoraciones", distinct=True)
    )

    return render(request, "perfil.html", {
        "usuario": usuario_concreto,
        "alojs": alojamientos_del_perfil,
        "media_alojamientos": datos_valoraciones["media"],
        "total_valoraciones_alojamientos": datos_valoraciones["total"],
    })


@login_required
def editar_perfil(request):
    perfil, created = Usuario.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = EditarPerfilForm(request.POST, request.FILES, instance=perfil)
        if form.is_valid():
            form.save()
            return redirect("perfil", username=request.user.username)
    else:
        form = EditarPerfilForm(instance=perfil)

    return render(request, "editar_perfil.html", {
        "form": form,
        "perfil": perfil,
    })