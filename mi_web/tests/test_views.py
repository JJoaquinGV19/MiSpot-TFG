from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from ..models import Usuario


class HomeViewTest(TestCase):

    def test_home_devuelve_200(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "index.html")
        self.assertIn("alojamientos", response.context)

    def test_home_personas_no_valido_muestra_error(self):
        response = self.client.get(reverse("home"), {
            "personas": "abc"
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["error_busqueda"],
            "La cantidad de personas no es válida."
        )

    def test_home_fechas_invalidas_muestra_error(self):
        response = self.client.get(reverse("home"), {
            "fecha_entrada": "2026-06-10",
            "fecha_salida": "2026-06-09"
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["error_busqueda"],
            "La fecha de salida debe ser posterior a la fecha de entrada."
        )


class RegistroViewTest(TestCase):

    def test_registro_get_devuelve_200(self):
        response = self.client.get(reverse("registro"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "registro.html")
        self.assertIn("form", response.context)

    def test_registro_post_invalido_no_crea_usuario(self):
        data = {
            "username": "juan",
            "email": "",
            "password1": "ClaveSegura12345",
            "password2": "ClaveSegura12345",
            "nombre": "Juan",
            "apellidos": "Pérez",
            "telefono": "",
            "biografia": "Bio de prueba",
        }

        response = self.client.post(reverse("registro"), data=data)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "registro.html")


class MisFavoritosViewTest(TestCase):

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
        self.usuario.save()

    def test_mis_favoritos_sin_login_redirige(self):
        response = self.client.get(reverse("mis_favoritos"))

        self.assertEqual(response.status_code, 302)

    def test_mis_favoritos_con_login_devuelve_200(self):
        self.client.login(
            username="pepe",
            password="ClaveSegura12345"
        )

        response = self.client.get(reverse("mis_favoritos"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "mis_favoritos.html")
        self.assertIn("favoritos", response.context)


class AtencionClienteViewTest(TestCase):

    def test_atencion_cliente_get_devuelve_200(self):
        response = self.client.get(reverse("atencion_cliente"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "atencion_cliente.html")
        self.assertIn("form", response.context)

    def test_atencion_cliente_post_valido_envia_email_y_redirige(self):
        data = {
            "nombre": "Pepe",
            "email": "pepe@test.com",
            "asunto": "Duda",
            "mensaje": "Tengo una duda sobre la aplicación."
        }

        with patch("mi_web.views.enviar_email_atencion_cliente") as mock_email:
            response = self.client.post(
                reverse("atencion_cliente"),
                data=data
            )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("atencion_cliente"))

        mock_email.assert_called_once_with(
            nombre="Pepe",
            email_cliente="pepe@test.com",
            asunto="Duda",
            mensaje="Tengo una duda sobre la aplicación."
        )

    def test_atencion_cliente_post_invalido_no_envia_email(self):
        data = {
            "nombre": "Pepe",
            "email": "correo-no-valido",
            "asunto": "Duda",
            "mensaje": "Tengo una duda."
        }

        with patch("mi_web.views.enviar_email_atencion_cliente") as mock_email:
            response = self.client.post(
                reverse("atencion_cliente"),
                data=data
            )

        self.assertEqual(response.status_code, 200)
        mock_email.assert_not_called()