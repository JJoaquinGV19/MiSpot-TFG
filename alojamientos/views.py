from django.shortcuts import render, redirect, get_object_or_404
from .forms import AlojamientoForm
from .models import Alojamiento, Servicio, FotosAlojamiento
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Avg
from django.contrib import messages


@login_required
def regalojamiento(request):
    if request.method == "POST":
        form = AlojamientoForm(request.POST, request.FILES)

        print("ARCHIVOS RECIBIDOS:", request.FILES)
        print("NÚMERO DE IMÁGENES:", len(request.FILES.getlist("imagenes")))

        if form.is_valid():
            alojamiento = form.save(commit=False)
            alojamiento.propietario = request.user
            alojamiento.save()
            form.save_m2m()

            imagenes = request.FILES.getlist("imagenes")

            for i, imagen in enumerate(imagenes):
                FotosAlojamiento.objects.create(
                    alojamiento=alojamiento,
                    imagen=imagen,
                    es_principal=(i == 0)
                )

            messages.success(request, "Alojamiento publicado correctamente.")
            return redirect("home")
    else:
        form = AlojamientoForm()

    return render(request, "regalojamiento.html", {
        "form": form,
        "servicios": Servicio.objects.all(),
    })


def detalle_alojamiento(request, id):
    alojamiento = get_object_or_404(Alojamiento, id=id)

    valoraciones = alojamiento.valoraciones.all()
    media_valoraciones = valoraciones.aggregate(media=Avg("puntuacion"))["media"]
    total_valoraciones = valoraciones.count()

    return render(request, "detalle_alojamiento.html", {
        "alojamiento": alojamiento,
        "valoraciones": valoraciones,
        "media_valoraciones": media_valoraciones,
        "total_valoraciones": total_valoraciones,
    })


@login_required
def editar_alojamiento(request, id):
    alojamiento = get_object_or_404(Alojamiento, id=id, propietario=request.user)

    if request.method == "POST":
        form = AlojamientoForm(request.POST, request.FILES, instance=alojamiento)

        if form.is_valid():
            alojamiento = form.save()

            imagenes = request.FILES.getlist("imagenes")

            for imagen in imagenes:
                FotosAlojamiento.objects.create(
                    alojamiento=alojamiento,
                    imagen=imagen,
                    es_principal=not alojamiento.sus_fotos.exists()
                )

            messages.success(request, "Alojamiento actualizado correctamente.")
            return redirect("detalle_alojamiento", id=alojamiento.id)
    else:
        form = AlojamientoForm(instance=alojamiento)

    return render(request, "editar_alojamiento.html", {
        "form": form,
        "alojamiento": alojamiento,
    })


@login_required
def toggle_favorito(request, alojamiento_id):
    if request.method == "POST":
        alojamiento = get_object_or_404(Alojamiento, id=alojamiento_id)
        usuario = request.user.usuario

        if alojamiento in usuario.favoritos.all():
            usuario.favoritos.remove(alojamiento)
            es_favorito = False
        else:
            usuario.favoritos.add(alojamiento)
            es_favorito = True

        return JsonResponse({
            "es_favorito": es_favorito
        })

    return JsonResponse({"error": "Método no permitido"}, status=400)


@login_required
def eliminar_alojamiento(request, alojamiento_id):
    alojamiento = get_object_or_404(Alojamiento, id=alojamiento_id)

    if request.user != alojamiento.propietario:
        messages.error(request, "Acción no permitida.")
        return redirect("detalle_alojamiento", id=alojamiento.id)

    if request.method == "POST":
        alojamiento.delete()
        messages.success(request, "Alojamiento eliminado.")
        return redirect("home")

    return redirect("detalle_alojamiento", id=alojamiento.id)