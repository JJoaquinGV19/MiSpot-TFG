from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User

from ..models import Usuario


class UsuarioModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="pepe",
            email="pepe@test.com",
            password="ClaveSegura12345"
        )

        self.usuario, _ = Usuario.objects.get_or_create(
            user=self.user
        )

        self.usuario.nombre = "Pepe"
        self.usuario.apellidos = "García"
        self.usuario.biografia = "Usuario de prueba"
        self.usuario.valoracion_media = Decimal("0.00")
        self.usuario.save()

    def test_str_devuelve_nombre_de_usuario(self):
        self.assertEqual(str(self.usuario), "pepe")

    def test_getfullname_devuelve_nombre_completo(self):
        self.assertEqual(self.usuario.getfullname(), "Pepe García")

    def test_usuario_guarda_datos_basicos(self):
        self.assertEqual(self.usuario.nombre, "Pepe")
        self.assertEqual(self.usuario.apellidos, "García")
        self.assertEqual(self.usuario.biografia, "Usuario de prueba")
        self.assertEqual(self.usuario.valoracion_media, Decimal("0.00"))