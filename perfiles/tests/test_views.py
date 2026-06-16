from decimal import Decimal

from django.test import TestCase, RequestFactory
from django.urls import reverse
from django.contrib.auth.models import User, AnonymousUser

from mi_web.models import Usuario
from alojamientos.models import Alojamiento
from ..views import editar_perfil


class PerfilViewTest(TestCase):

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
        self.usuario.biografia = "Biografía de prueba"
        self.usuario.save()

        self.alojamiento = Alojamiento.objects.create(
            propietario=self.user,
            titulo="Apartamento de Pepe",
            tipo_espacio="apartamento",
            descripcion="Descripción del alojamiento.",
            precio=Decimal("60.00"),
            capacidad=2
        )

    def test_perfil_devuelve_200(self):
        response = self.client.get(
            reverse("perfil", args=[self.user.username])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "perfil.html")
        self.assertEqual(response.context["usuario"], self.usuario)
        self.assertIn("alojs", response.context)

    def test_perfil_muestra_alojamientos_del_usuario(self):
        response = self.client.get(
            reverse("perfil", args=[self.user.username])
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(self.alojamiento, response.context["alojs"])

    def test_perfil_usuario_inexistente_devuelve_404(self):
        response = self.client.get(
            reverse("perfil", args=["usuario_inexistente"])
        )

        self.assertEqual(response.status_code, 404)


class EditarPerfilViewTest(TestCase):

    def setUp(self):
        self.factory = RequestFactory()

        self.user = User.objects.create_user(
            username="maria",
            email="maria@test.com",
            password="ClaveSegura12345"
        )

        self.usuario, _ = Usuario.objects.get_or_create(
            user=self.user
        )

        self.usuario.nombre = "María"
        self.usuario.apellidos = "López"
        self.usuario.biografia = "Biografía inicial"
        self.usuario.save()

    def test_editar_perfil_sin_login_redirige(self):
        request = self.factory.get("/editar/")
        request.user = AnonymousUser()

        response = editar_perfil(request)

        self.assertEqual(response.status_code, 302)

    def test_editar_perfil_con_login_devuelve_200(self):
        request = self.factory.get("/editar/")
        request.user = self.user

        response = editar_perfil(request)

        self.assertEqual(response.status_code, 200)

    def test_editar_perfil_post_actualiza_datos(self):
        data = {
            "nombre": "María Actualizada",
            "apellidos": "López Pérez",
            "telefono": "",
            "biografia": "Biografía actualizada desde el test.",
        }

        request = self.factory.post("/editar/", data=data)
        request.user = self.user

        response = editar_perfil(request)

        self.assertEqual(response.status_code, 302)

        self.usuario.refresh_from_db()

        self.assertEqual(self.usuario.nombre, "María Actualizada")
        self.assertEqual(self.usuario.apellidos, "López Pérez")
        self.assertEqual(
            self.usuario.biografia,
            "Biografía actualizada desde el test."
        )