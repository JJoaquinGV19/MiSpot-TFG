from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings


def enviar_email_atencion_cliente(nombre, email_cliente, asunto, mensaje):
    logo_url = "https://media.discordapp.net/attachments/1293240181733986415/1501292332555960390/logofondo.png?ex=69fb8af0&is=69fa3970&hm=eb91cd348e0b95a2fa75827e95e0450f89f329404d1163f2ec6d4a955b6d218f&=&format=webp&quality=lossless"

    context = {
        "nombre": nombre,
        "email_cliente": email_cliente,
        "asunto": asunto,
        "mensaje": mensaje,
        "logo_url": logo_url,
    }

    html_content = render_to_string(
        "email_atencion_cliente.html",
        context
    )

    text_content = strip_tags(html_content)

    email = EmailMultiAlternatives(
        subject=f"MiSpot: Consulta recibida - {asunto}",
        body=text_content,
        from_email=settings.EMAIL_HOST_USER,
        to=[
            email_cliente,
            settings.EMAIL_HOST_USER,
        ],
        reply_to=[
            email_cliente,
        ],
    )

    email.attach_alternative(html_content, "text/html")
    email.send(fail_silently=False)