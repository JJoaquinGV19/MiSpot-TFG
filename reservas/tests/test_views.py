from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from alojamientos.models import Alojamiento
from ..models import Reserva, Valoracion


class ReservasViewsTest(TestCase):

    def setUp(self):
        self.propietario = User.objects.create_user(
            username="propietario",
            password="ClaveSegura12345"
        )

        self.viajero = User.objects.create_user(
            username="viajero",
            password="ClaveSegura12345"
        )

        self.otro_usuario = User.objects.create_user(
            username="otro",
            password="ClaveSegura12345"
        )

        self.alojamiento = Alojamiento.objects.create(
            propietario=self.propietario,
            titulo="Apartamento de prueba",
            tipo_espacio="apartamento",
            descripcion="Descripción de prueba",
            precio=Decimal("60.00"),
            capacidad=2
        )

        self.reserva = Reserva.objects.create(
            alojamiento=self.alojamiento,
            propietario=self.propietario,
            viajero=self.viajero,
            fecha_inicio=date(2026, 6, 10),
            fecha_fin=date(2026, 6, 12),
            precio_total=120.00,
            estado_reserva="pendiente"
        )

    def test_crear_reserva_sin_login_redirige(self):
        response = self.client.get(
            reverse("crear_reserva", args=[self.alojamiento.id])
        )

        self.assertEqual(response.status_code, 302)

    def test_crear_reserva_con_login_devuelve_200(self):
        self.client.login(
            username="viajero",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("crear_reserva", args=[self.alojamiento.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "crear_reserva.html")
        self.assertIn("form", response.context)
        self.assertIn("alojamiento", response.context)
        self.assertIn("fechas_ocupadas", response.context)

    def test_crear_reserva_post_crea_reserva(self):
        self.client.login(
            username="viajero",
            password="ClaveSegura12345"
        )

        data = {
            "fecha_inicio": "2026-07-01",
            "fecha_fin": "2026-07-04",
        }

        response = self.client.post(
            reverse("crear_reserva", args=[self.alojamiento.id]),
            data=data
        )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("mis_reservas"))

        self.assertTrue(
            Reserva.objects.filter(
                alojamiento=self.alojamiento,
                viajero=self.viajero,
                fecha_inicio=date(2026, 7, 1),
                fecha_fin=date(2026, 7, 4),
                estado_reserva="pendiente"
            ).exists()
        )

    def test_mis_reservas_sin_login_redirige(self):
        response = self.client.get(reverse("mis_reservas"))

        self.assertEqual(response.status_code, 302)

    def test_mis_reservas_con_login_devuelve_200(self):
        self.client.login(
            username="viajero",
            password="ClaveSegura12345"
        )

        response = self.client.get(reverse("mis_reservas"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "mis_reservas.html")
        self.assertIn("mis_viajes", response.context)
        self.assertIn("mis_solicitudes", response.context)

    def test_reservas_recibidas_propietario_devuelve_200(self):
        self.client.login(
            username="propietario",
            password="ClaveSegura12345"
        )

        response = self.client.get(reverse("reservas_recibidas"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "reservas_recibidas.html")
        self.assertIn("solicitudes", response.context)

    def test_gestionar_reserva_confirmar_cambia_estado(self):
        self.client.login(
            username="propietario",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("gestionar_reserva", args=[self.reserva.id, "confirmar"])
        )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("reservas_recibidas"))

        self.reserva.refresh_from_db()

        self.assertEqual(self.reserva.estado_reserva, "confirmada")

    def test_gestionar_reserva_rechazar_cambia_estado(self):
        self.client.login(
            username="propietario",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("gestionar_reserva", args=[self.reserva.id, "rechazar"])
        )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("reservas_recibidas"))

        self.reserva.refresh_from_db()

        self.assertEqual(self.reserva.estado_reserva, "cancelada")

    def test_otro_usuario_no_puede_gestionar_reserva(self):
        self.client.login(
            username="otro",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("gestionar_reserva", args=[self.reserva.id, "confirmar"])
        )

        self.assertEqual(response.status_code, 404)

    def test_detalle_reserva_viajero_devuelve_200(self):
        self.client.login(
            username="viajero",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("detalle_reserva", args=[self.reserva.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "detalle_reserva.html")
        self.assertEqual(response.context["reserva"], self.reserva)
        self.assertEqual(response.context["noches"], 2)

    def test_detalle_reserva_propietario_devuelve_200(self):
        self.client.login(
            username="propietario",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("detalle_reserva", args=[self.reserva.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "detalle_reserva.html")
        self.assertEqual(response.context["reserva"], self.reserva)

    def test_detalle_reserva_usuario_no_participante_redirige(self):
        self.client.login(
            username="otro",
            password="ClaveSegura12345"
        )

        response = self.client.get(
            reverse("detalle_reserva", args=[self.reserva.id])
        )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("mis_reservas"))

    def test_viajero_puede_valorar_reserva_confirmada(self):
        self.reserva.estado_reserva = "confirmada"
        self.reserva.save()

        self.client.login(
            username="viajero",
            password="ClaveSegura12345"
        )

        data = {
            "accion": "crear_valoracion",
            "puntuacion": "5",
            "comentario": "Todo perfecto."
        }

        response = self.client.post(
            reverse("detalle_reserva", args=[self.reserva.id]),
            data=data
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            Valoracion.objects.filter(
                reserva=self.reserva,
                usuario=self.viajero,
                puntuacion=5,
                comentario="Todo perfecto."
            ).exists()
        )

    def test_no_puede_valorar_reserva_pendiente(self):
        self.client.login(
            username="viajero",
            password="ClaveSegura12345"
        )

        data = {
            "accion": "crear_valoracion",
            "puntuacion": "5",
            "comentario": "Intento valorar una reserva pendiente."
        }

        response = self.client.post(
            reverse("detalle_reserva", args=[self.reserva.id]),
            data=data
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Valoracion.objects.filter(
                reserva=self.reserva
            ).exists()
        )