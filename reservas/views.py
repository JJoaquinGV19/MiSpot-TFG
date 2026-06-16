from datetime import timedelta

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from alojamientos.models import Alojamiento
from .models import Reserva, Valoracion
from .forms import ReservaForm, ValoracionForm


@login_required
def solicitar_reserva(request, alojamiento_id):
    alojamiento = get_object_or_404(Alojamiento, id=alojamiento_id)

    reservas_ocupadas = Reserva.objects.filter(
        alojamiento=alojamiento,
        estado_reserva__in=['pendiente', 'confirmada']
    )

    fechas_ocupadas = []

    for reserva_ocupada in reservas_ocupadas:
        fecha = reserva_ocupada.fecha_inicio

        while fecha < reserva_ocupada.fecha_fin:
            fechas_ocupadas.append(fecha.isoformat())
            fecha += timedelta(days=1)

    if request.method == 'POST':
        form = ReservaForm(request.POST)

        if form.is_valid():
            reserva = form.save(commit=False)

            solapada = Reserva.objects.filter(
                alojamiento=alojamiento,
                fecha_inicio__lt=reserva.fecha_fin,
                fecha_fin__gt=reserva.fecha_inicio,
                estado_reserva__in=['pendiente', 'confirmada']
            ).exists()

            if solapada:
                messages.error(
                    request,
                    "Lo sentimos, estas fechas ya están ocupadas."
                )

            else:
                dias = (reserva.fecha_fin - reserva.fecha_inicio).days

                if dias <= 0:
                    messages.error(
                        request,
                        "La fecha de fin debe ser posterior a la de inicio."
                    )

                else:
                    reserva.alojamiento = alojamiento
                    reserva.propietario = alojamiento.propietario
                    reserva.viajero = request.user
                    reserva.precio_total = dias * float(alojamiento.precio)
                    reserva.estado_reserva = 'pendiente'
                    reserva.save()

                    messages.success(
                        request,
                        "¡Reserva solicitada con éxito!"
                    )

                    return redirect('mis_reservas')

        else:
            messages.error(
                request,
                "Revisa los datos del formulario."
            )

    else:
        form = ReservaForm()

    return render(request, 'crear_reserva.html', {
        'alojamiento': alojamiento,
        'form': form,
        'fechas_ocupadas': fechas_ocupadas,
    })


@login_required
def mis_reservas(request):
    mis_viajes = Reserva.objects.filter(
        viajero=request.user
    ).select_related(
        'alojamiento',
        'propietario'
    ).order_by('-fecha_creacion')

    mis_solicitudes = Reserva.objects.filter(
        propietario=request.user
    ).select_related(
        'alojamiento',
        'viajero'
    ).order_by('-fecha_creacion')

    return render(request, 'mis_reservas.html', {
        'mis_viajes': mis_viajes,
        'mis_solicitudes': mis_solicitudes
    })


@login_required
def reservas_recibidas(request):
    solicitudes = Reserva.objects.filter(
        propietario=request.user
    ).select_related(
        'alojamiento',
        'viajero'
    ).order_by('-fecha_creacion')

    return render(request, 'reservas_recibidas.html', {
        'solicitudes': solicitudes
    })


@login_required
def gestionar_reserva(request, reserva_id, accion):
    reserva = get_object_or_404(
        Reserva,
        id=reserva_id,
        propietario=request.user
    )

    if accion == 'confirmar':
        reserva.estado_reserva = 'confirmada'
        messages.success(
            request,
            "Reserva confirmada. El viajero ya puede escribir una reseña."
        )

    elif accion == 'rechazar':
        reserva.estado_reserva = 'cancelada'
        messages.warning(
            request,
            "Reserva rechazada."
        )

    reserva.save()

    return redirect('reservas_recibidas')


@login_required
def detalle_reserva(request, reserva_id):
    reserva = get_object_or_404(
        Reserva.objects.select_related(
            'alojamiento',
            'viajero',
            'propietario'
        ),
        id=reserva_id
    )

    if request.user != reserva.viajero and request.user != reserva.propietario:
        return redirect('mis_reservas')

    noches = (reserva.fecha_fin - reserva.fecha_inicio).days

    valoracion_existente = Valoracion.objects.filter(
        reserva=reserva
    ).select_related(
        'usuario'
    ).first()

    puede_valorar = (
        request.user == reserva.viajero
        and reserva.estado_reserva == 'confirmada'
        and valoracion_existente is None
    )

    abrir_modal_valoracion = False

    if request.method == 'POST' and request.POST.get('accion') == 'crear_valoracion':
        if not puede_valorar:
            messages.error(
                request,
                "No puedes valorar esta reserva."
            )
            return redirect('detalle_reserva', reserva_id=reserva.id)

        valoracion_form = ValoracionForm(request.POST)

        if valoracion_form.is_valid():
            valoracion = valoracion_form.save(commit=False)
            valoracion.usuario = request.user
            valoracion.alojamiento = reserva.alojamiento
            valoracion.reserva = reserva
            valoracion.save()

            messages.success(
                request,
                "Tu reseña se ha guardado correctamente."
            )

            return redirect('detalle_reserva', reserva_id=reserva.id)

        else:
            messages.error(
                request,
                "Revisa los datos de la reseña."
            )
            abrir_modal_valoracion = True

    else:
        valoracion_form = ValoracionForm()

    return render(request, 'detalle_reserva.html', {
        'reserva': reserva,
        'noches': noches,
        'valoracion_form': valoracion_form,
        'valoracion_existente': valoracion_existente,
        'puede_valorar': puede_valorar,
        'abrir_modal_valoracion': abrir_modal_valoracion,
    })