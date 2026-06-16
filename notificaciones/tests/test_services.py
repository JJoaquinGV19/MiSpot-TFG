from types import SimpleNamespace
from unittest.mock import patch

from django.test import TestCase
from django.contrib.auth.models import User

from ..models import Notificacion
from .. import services


class NotificacionesServicesTest(TestCase):

    def setUp(self):
        self.propietario = User.objects.create_user(
            username="propietario",
            email="propietario@test.com",
            password="ClaveSegura12345"
        )

        self.viajero = User.objects.create_user(
            username="viajero",
            email="viajero@test.com",
            password="ClaveSegura12345"
        )

        self.alojamiento = SimpleNamespace(
            titulo="Apartamento de prueba"
        )

        self.reserva = SimpleNamespace(
            propietario=self.propietario,
            viajero=self.viajero,
            alojamiento=self.alojamiento
        )

    def test_enviar_email_no_hace_nada_si_usuario_no_tiene_email(self):
        usuario_sin_email = User.objects.create_user(
            username="sinemail",
            email="",
            password="ClaveSegura12345"
        )

        with patch.object(services, "EmailMultiAlternatives") as mock_email:
            services.enviar_email_notificacion(
                usuario=usuario_sin_email,
                mensaje="Mensaje de prueba",
                titulo="Título de prueba"
            )

        mock_email.assert_not_called()

    def test_enviar_email_notificacion_envia_correo(self):
        with patch.object(services, "render_to_string", return_value="<p>Mensaje</p>"):
            with patch.object(services, "EmailMultiAlternatives") as mock_email:
                instancia_email = mock_email.return_value

                services.enviar_email_notificacion(
                    usuario=self.viajero,
                    mensaje="Tu reserva ha sido confirmada",
                    titulo="Reserva Confirmada",
                    reserva=self.reserva
                )

        mock_email.assert_called_once()
        instancia_email.attach_alternative.assert_called_once_with(
            "<p>Mensaje</p>",
            "text/html"
        )
        instancia_email.send.assert_called_once_with(fail_silently=False)

    def test_notificar_reserva_creada_crea_dos_notificaciones(self):
        with patch.object(services, "enviar_email_notificacion") as mock_email:
            services.notificar_reserva_creada(self.reserva)

        self.assertEqual(Notificacion.objects.count(), 2)

        self.assertTrue(
            Notificacion.objects.filter(
                usuario=self.propietario,
                mensaje="Tienes una nueva solicitud de reserva en Apartamento de prueba"
            ).exists()
        )

        self.assertTrue(
            Notificacion.objects.filter(
                usuario=self.viajero,
                mensaje="Has solicitado una reserva en Apartamento de prueba"
            ).exists()
        )

        self.assertEqual(mock_email.call_count, 2)

    def test_notificar_reserva_confirmada_crea_notificacion_para_viajero(self):
        with patch.object(services, "enviar_email_notificacion") as mock_email:
            services.notificar_reserva_confirmada(self.reserva)

        self.assertEqual(Notificacion.objects.count(), 1)

        notificacion = Notificacion.objects.first()

        self.assertEqual(notificacion.usuario, self.viajero)
        self.assertIn("ha sido confirmada", notificacion.mensaje)

        mock_email.assert_called_once()