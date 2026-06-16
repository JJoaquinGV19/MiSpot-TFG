from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .models import Notificacion

def enviar_email_notificacion(usuario, mensaje, titulo="Nueva notificación", reserva=None):
    if not usuario.email:
        return

    context = {
        'usuario': usuario,
        'mensaje': mensaje,
        'titulo': titulo,
        'reserva': reserva,
        'logo_url': 'https://media.discordapp.net/attachments/1293240181733986415/1501292332555960390/logofondo.png?ex=69fb8af0&is=69fa3970&hm=eb91cd348e0b95a2fa75827e95e0450f89f329404d1163f2ec6d4a955b6d218f&=&format=webp&quality=lossless', 
    }

    html_content = render_to_string('notificacion_reserva.html', context)
    text_content = strip_tags(html_content)

    email = EmailMultiAlternatives(
        subject=f"MiSpot: {titulo}",
        body=text_content,
        from_email=settings.EMAIL_HOST_USER,
        to=[usuario.email],
    )
    email.attach_alternative(html_content, "text/html")
    email.send(fail_silently=False)

def notificar_reserva_creada(reserva):
    m_prop = f"Tienes una nueva solicitud de reserva en {reserva.alojamiento.titulo}"
    m_viaj = f"Has solicitado una reserva en {reserva.alojamiento.titulo}"

    Notificacion.objects.create(usuario=reserva.propietario, mensaje=m_prop)
    enviar_email_notificacion(reserva.propietario, m_prop, "Nueva Solicitud Recibida", reserva)

    Notificacion.objects.create(usuario=reserva.viajero, mensaje=m_viaj)
    enviar_email_notificacion(reserva.viajero, m_viaj, "Confirmación de Solicitud", reserva)

def notificar_reserva_confirmada(reserva):
    mensaje = f"¡Buenas noticias! Tu reserva en {reserva.alojamiento.titulo} ha sido confirmada ✅"
    Notificacion.objects.create(usuario=reserva.viajero, mensaje=mensaje)
    enviar_email_notificacion(reserva.viajero, mensaje, "Reserva Confirmada", reserva)
