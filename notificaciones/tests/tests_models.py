from django.test import TestCase
from django.contrib.auth.models import User

from ..models import Notificacion


class NotificacionModelTest(TestCase):

    def setUp(self):
        self.usuario = User.objects.create_user(
            username="usuario",
            email="usuario@test.com",
            password="ClaveSegura12345"
        )

    def test_notificacion_se_crea_correctamente(self):
        notificacion = Notificacion.objects.create(
            usuario=self.usuario,
            mensaje="Tienes una nueva notificación"
        )

        self.assertEqual(notificacion.usuario, self.usuario)
        self.assertEqual(notificacion.mensaje, "Tienes una nueva notificación")
        self.assertFalse(notificacion.leida)

    def test_str_devuelve_mensaje(self):
        notificacion = Notificacion.objects.create(
            usuario=self.usuario,
            mensaje="Reserva confirmada"
        )

        self.assertEqual(str(notificacion), "Reserva confirmada")