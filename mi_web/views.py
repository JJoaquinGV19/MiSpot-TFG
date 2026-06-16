import json
import math
import urllib.parse
import urllib.request

from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.utils.dateparse import parse_date
from django.db.models import Q
from django.contrib.auth.decorators import login_required

from alojamientos.models import Alojamiento
from .forms import RegistroUsuarioForm
from .forms import AtencionClienteForm
from django.contrib import messages
from django.conf import settings
from .services import enviar_email_atencion_cliente

from reservas.models import Reserva


def geocodificar_lugar(texto):
    
    consultas = [
        texto,
        f"{texto}, España",
    ]

    for consulta in consultas:
        params = urllib.parse.urlencode({
            "format": "json",
            "q": consulta,
            "limit": 1,
            "addressdetails": 1,
            "accept-language": "es",
            "countrycodes": "es",
        })

        url = f"https://nominatim.openstreetmap.org/search?{params}"

        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "MiSpot-Django-App/1.0"
            }
        )

        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                data = json.loads(response.read().decode("utf-8"))

            if data:
                resultado = data[0]

                return {
                    "lat": float(resultado["lat"]),
                    "lon": float(resultado["lon"]),
                    "nombre": resultado.get("display_name", consulta),
                    "boundingbox": resultado.get("boundingbox"),
                }

        except Exception:
            continue

    return None


def home(request):
    alojamientos = Alojamiento.objects.all().select_related(
        "propietario"
    ).prefetch_related(
        "sus_fotos",
        "servicios_incluidos"
    ).order_by("-fecha_creacion")

    destino = request.GET.get("destino", "").strip()
    fecha_entrada = request.GET.get("fecha_entrada", "").strip()
    fecha_salida = request.GET.get("fecha_salida", "").strip()
    tipo_espacio = request.GET.get("tipo_espacio", "").strip()
    personas = request.GET.get("personas", "").strip()

    error_busqueda = None

    # FILTRO POR TIPO DE ESPACIO
    if tipo_espacio:
        alojamientos = alojamientos.filter(
            tipo_espacio=tipo_espacio
        )

    # FILTRO POR PERSONAS
    if personas:
        try:
            personas_int = int(personas)

            if personas_int > 0:
                alojamientos = alojamientos.filter(
                    capacidad__gte=personas_int
                )

        except ValueError:
            error_busqueda = "La cantidad de personas no es válida."

    # FILTRO POR FECHAS DISPONIBLES
    entrada_date = parse_date(fecha_entrada) if fecha_entrada else None
    salida_date = parse_date(fecha_salida) if fecha_salida else None

    if entrada_date and salida_date:
        if salida_date <= entrada_date:
            error_busqueda = "La fecha de salida debe ser posterior a la fecha de entrada."
        else:
            alojamientos_ocupados = Reserva.objects.filter(
                fecha_inicio__lt=salida_date,
                fecha_fin__gt=entrada_date,
                estado_reserva__in=["pendiente", "confirmada"]
            ).values_list("alojamiento_id", flat=True)

            alojamientos = alojamientos.exclude(
                id__in=alojamientos_ocupados
            )

    # FILTRO POR DESTINO
    if destino:
        filtro_texto = (
            Q(direccion__icontains=destino) |
            Q(titulo__icontains=destino) |
            Q(descripcion__icontains=destino)
        )

        ids_geograficos = []

        lugar = geocodificar_lugar(destino)

        if lugar:
            boundingbox = lugar.get("boundingbox")
            print(f"Boundingbox para '{destino}': {boundingbox}")
            if boundingbox:
                lat_min = float(boundingbox[0])
                lat_max = float(boundingbox[1])
                lon_min = float(boundingbox[2])
                lon_max = float(boundingbox[3])

                ids_geograficos = alojamientos.filter(
                    latitud__isnull=False,
                    longitud__isnull=False,
                    latitud__gte=lat_min,
                    latitud__lte=lat_max,
                    longitud__gte=lon_min,
                    longitud__lte=lon_max,
                ).values_list("id", flat=True)

        alojamientos = alojamientos.filter(
            filtro_texto | Q(id__in=ids_geograficos)
        )

    return render(request, "index.html", {
        "alojamientos": alojamientos,
        "tipos_espacio": Alojamiento.TIPO_CHOICES,

        "destino": destino,
        "fecha_entrada": fecha_entrada,
        "fecha_salida": fecha_salida,
        "tipo_espacio_seleccionado": tipo_espacio,
        "personas": personas,

        "error_busqueda": error_busqueda,
    })


def registro(request):
    if request.method == "POST":
        form = RegistroUsuarioForm(request.POST, request.FILES)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = RegistroUsuarioForm()

    return render(request, "registro.html", {
        "form": form
    })

@login_required
def mis_favoritos(request):
    favoritos = request.user.usuario.favoritos.all()
    return render(request, "mis_favoritos.html", {
        "favoritos": favoritos
    })

def atencion_cliente(request):
    if request.method == "POST":
        form = AtencionClienteForm(request.POST)

        if form.is_valid():
            nombre = form.cleaned_data["nombre"]
            email_cliente = form.cleaned_data["email"]
            asunto = form.cleaned_data["asunto"]
            mensaje = form.cleaned_data["mensaje"]

            try:
                enviar_email_atencion_cliente(
                    nombre=nombre,
                    email_cliente=email_cliente,
                    asunto=asunto,
                    mensaje=mensaje
                )

                messages.success(
                    request,
                    "Tu consulta se ha enviado correctamente. Recibirás una copia en tu correo."
                )

                return redirect("atencion_cliente")

            except Exception as error:
                print(error)

                messages.error(
                    request,
                    "No se ha podido enviar el correo. Inténtalo de nuevo más tarde."
                )

        else:
            messages.error(
                request,
                "Revisa los datos del formulario."
            )

    else:
        form = AtencionClienteForm()

    return render(request, "atencion_cliente.html", {
        "form": form
    })