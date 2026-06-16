from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from mi_web.models import Usuario
from ..models import Servicio, Alojamiento


class AlojamientoViewsTest(TestCase):

    def setUp(self):
        self.propietario = User.objects.create_user(
            username="propietario",
            password="ClaveSegura12345"
        )

        self.otro_usuario = User.objects.create_user(
            username="otro",
            password="ClaveSegura12345"
        )

        self.usuario_normal = User.objects.create_user(
            username="usuario",
            password="ClaveSegura12345"
        )

        self.perfil_usuario, _ = Usuario.objects.get_or_create(
            user=self.usuario_normal
        )

        self.servicio = Servicio.objects.create(
            nombre="WiFi",
            icono="fa-wifi"
        )

        self.alojamiento = Alojamiento.objects.create(
            propietario=self.propietario,
            titulo="Apartamento de prueba",
            tipo_espacio="apartamento",
            descripcion="Descripción de prueba",
            precio=Decimal("60.00"),
            capacidad=2,
            direccion="Calle Prueba 1"
        )

    def test_publicar_alojamiento_sin_login_redirige(self):
        response = self.client.get(reverse("regalojamiento"))

        self.assertEqual(response.status_code, 302)

    def test_publicar_alojamiento_con_login_muestra_formulario(self):
        self.client.login(
            username="propietario",
            password="ClaveSegura12345"
        )

        response = self.client.get(reverse("regalojamiento"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "regalojamiento.html")
        self.assertIn("form", response.context)

    def test_publicar_alojamiento_post_crea_alojamiento(self):
        self.client.login(
            username="propietario",
            password="ClaveSegura12345"
        )

        data = {
            "titulo": "Nuevo alojamiento",
            "tipo_espacio": "apartamento",
            "descripcion": "Descripción del nuevo alojamiento",
            "precio": "75.00",
            "capacidad": 3,
            "direccion": "Calle Nueva 2",
            "latitud": "",
            "longitud": "",
            "servicios_incluidos": [self.servicio.id],
            "estado_publicacion": "on",
        }

        with patch("builtins.print"):
            response = self.client.post(
                reverse("regalojamiento"),
                data=data
            )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("home"))

        self.assertTrue(
            Alojamiento.objects.filter(titulo="Nuevo alojamiento").exists()
        )

    def test_detalle_alojamiento_devuelve_200(self):
        response = self.client.get(
            reverse("detalle_alojamiento", args=[self.alojamiento.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "detalle_alojamiento.html")
        self.assertEqual(response.context["alojamiento"], self.alojamiento)

    def test_editar_alojamiento_sin_login_redirige(self):
        response = self.client.get(
            reverse("editar_alojamiento", args=[self.alojamiento.id])
        )

        self.assertEqual(response.status_code, 302)

    def test_editar_alojamiento_propietario_puede_entrar(self):
        self.client.login(
            username="propietario",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("editar_alojamiento", args=[self.alojamiento.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "editar_alojamiento.html")

    def test_editar_alojamiento_otro_usuario_no_puede_entrar(self):
        self.client.login(
            username="otro",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("editar_alojamiento", args=[self.alojamiento.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_favorito_anade_alojamiento(self):
        self.client.login(
            username="usuario",
            password="ClaveSegura12345"
        )

        response = self.client.post(
            reverse("toggle_favorito", args=[self.alojamiento.id])
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertTrue(data["es_favorito"])

        self.perfil_usuario.refresh_from_db()
        self.assertIn(self.alojamiento, self.perfil_usuario.favoritos.all())

    def test_eliminar_alojamiento_otro_usuario_no_puede(self):
        self.client.login(
            username="otro",
            password="ClaveSegura12345"
        )

        response = self.client.post(
            reverse("eliminar_alojamiento", args=[self.alojamiento.id])
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Alojamiento.objects.filter(id=self.alojamiento.id).exists()
        )

    def test_eliminar_alojamiento_propietario_puede(self):
        self.client.login(
            username="propietario",
            password="ClaveSegura12345"
        )

        response = self.client.post(
            reverse("eliminar_alojamiento", args=[self.alojamiento.id])
        )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("home"))

        self.assertFalse(
            Alojamiento.objects.filter(id=self.alojamiento.id).exists()
        )