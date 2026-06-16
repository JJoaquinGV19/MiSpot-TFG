from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User

from alojamientos.models import Alojamiento
from ..models import Reserva, Valoracion


class ReservaModelTest(TestCase):

    def setUp(self):
        self.propietario = User.objects.create_user(
            username="propietario",
            password="ClaveSegura12345"
        )

        self.viajero = User.objects.create_user(
            username="viajero",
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

    def test_reserva_se_crea_correctamente(self):
        reserva = Reserva.objects.create(
            alojamiento=self.alojamiento,
            propietario=self.propietario,
            viajero=self.viajero,
            fecha_inicio=date(2026, 6, 10),
            fecha_fin=date(2026, 6, 12),
            precio_total=120.00
        )

        self.assertEqual(reserva.alojamiento, self.alojamiento)
        self.assertEqual(reserva.propietario, self.propietario)
        self.assertEqual(reserva.viajero, self.viajero)
        self.assertEqual(reserva.estado_reserva, "pendiente")
        self.assertEqual(reserva.precio_total, 120.00)

    def test_str_reserva_devuelve_texto_correcto(self):
        reserva = Reserva.objects.create(
            alojamiento=self.alojamiento,
            propietario=self.propietario,
            viajero=self.viajero,
            fecha_inicio=date(2026, 6, 10),
            fecha_fin=date(2026, 6, 12),
            precio_total=120.00
        )

        self.assertIn("Reserva", str(reserva))
        self.assertIn("Apartamento de prueba", str(reserva))


class ValoracionModelTest(TestCase):

    def setUp(self):
        self.propietario = User.objects.create_user(
            username="propietario",
            password="ClaveSegura12345"
        )

        self.viajero = User.objects.create_user(
            username="viajero",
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
            estado_reserva="confirmada"
        )

    def test_valoracion_se_crea_correctamente(self):
        valoracion = Valoracion.objects.create(
            usuario=self.viajero,
            alojamiento=self.alojamiento,
            reserva=self.reserva,
            puntuacion=4.5,
            comentario="Muy buen alojamiento."
        )

        self.assertEqual(valoracion.usuario, self.viajero)
        self.assertEqual(valoracion.alojamiento, self.alojamiento)
        self.assertEqual(valoracion.reserva, self.reserva)
        self.assertEqual(valoracion.puntuacion, 4.5)
        self.assertEqual(valoracion.comentario, "Muy buen alojamiento.")

    def test_str_valoracion_devuelve_texto_correcto(self):
        valoracion = Valoracion.objects.create(
            usuario=self.viajero,
            alojamiento=self.alojamiento,
            reserva=self.reserva,
            puntuacion=5.0,
            comentario="Excelente."
        )

        self.assertEqual(str(valoracion), "Puntuación 5.0 de viajero")