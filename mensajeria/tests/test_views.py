from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from alojamientos.models import Alojamiento
from ..models import Conversacion, Mensaje


class MensajeriaViewsTest(TestCase):

    def setUp(self):
        self.anfitrion = User.objects.create_user(
            username="anfitrion",
            password="ClaveSegura12345"
        )

        self.visitante = User.objects.create_user(
            username="visitante",
            password="ClaveSegura12345"
        )

        self.otro_usuario = User.objects.create_user(
            username="otro",
            password="ClaveSegura12345"
        )

        self.alojamiento = Alojamiento.objects.create(
            propietario=self.anfitrion,
            titulo="Apartamento de prueba",
            tipo_espacio="apartamento",
            descripcion="Descripción de prueba",
            precio=Decimal("60.00"),
            capacidad=2
        )

        self.conversacion = Conversacion.objects.create(
            usuario1=self.anfitrion,
            usuario2=self.visitante,
            alojamiento=self.alojamiento
        )

    def test_lista_conversaciones_sin_login_redirige(self):
        response = self.client.get(reverse("lista_conversaciones"))

        self.assertEqual(response.status_code, 302)

    def test_lista_conversaciones_con_login_devuelve_200(self):
        self.client.login(
            username="visitante",
            password="ClaveSegura12345"
        )

        response = self.client.get(reverse("lista_conversaciones"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "lista_conversaciones.html")
        self.assertIn("conversaciones", response.context)

    def test_iniciar_conversacion_crea_o_recupera_conversacion(self):
        self.client.login(
            username="visitante",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("iniciar_conversacion", args=[self.alojamiento.id])
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            Conversacion.objects.filter(
                usuario1=self.anfitrion,
                usuario2=self.visitante,
                alojamiento=self.alojamiento
            ).exists()
        )

    def test_propietario_no_puede_iniciar_conversacion_consigo_mismo(self):
        self.client.login(
            username="anfitrion",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("iniciar_conversacion", args=[self.alojamiento.id])
        )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            reverse("detalle_alojamiento", args=[self.alojamiento.id])
        )

    def test_ver_conversacion_participante_devuelve_200(self):
        self.client.login(
            username="visitante",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("ver_conversacion", args=[self.conversacion.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "conversacion.html")
        self.assertEqual(response.context["conversacion"], self.conversacion)
        self.assertIn("mensajes", response.context)
        self.assertIn("form", response.context)

    def test_ver_conversacion_usuario_no_participante_redirige(self):
        self.client.login(
            username="otro",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("ver_conversacion", args=[self.conversacion.id])
        )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("lista_conversaciones"))

    def test_enviar_mensaje_en_conversacion(self):
        self.client.login(
            username="visitante",
            password="ClaveSegura12345"
        )

        data = {
            "contenido": "Hola, me interesa el alojamiento."
        }

        response = self.client.post(
            reverse("ver_conversacion", args=[self.conversacion.id]),
            data=data
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            Mensaje.objects.filter(
                conversacion=self.conversacion,
                emisor=self.visitante,
                contenido="Hola, me interesa el alojamiento."
            ).exists()
        )