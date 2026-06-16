from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User

from ..models import Servicio, Alojamiento, FotosAlojamiento


class ServicioModelTest(TestCase):

    def test_str_devuelve_nombre(self):
        servicio = Servicio.objects.create(
            nombre="WiFi",
            icono="fa-wifi"
        )

        self.assertEqual(str(servicio), "WiFi")


class AlojamientoModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="propietario",
            password="ClaveSegura12345"
        )

        self.alojamiento = Alojamiento.objects.create(
            propietario=self.user,
            titulo="Apartamento de prueba",
            tipo_espacio="apartamento",
            descripcion="Descripción de prueba",
            precio=Decimal("60.00"),
            capacidad=2,
            direccion="Calle Prueba 1"
        )

    def test_str_devuelve_titulo(self):
        self.assertEqual(str(self.alojamiento), "Apartamento de prueba")

    def test_alojamiento_guarda_datos_basicos(self):
        self.assertEqual(self.alojamiento.propietario, self.user)
        self.assertEqual(self.alojamiento.titulo, "Apartamento de prueba")
        self.assertEqual(self.alojamiento.tipo_espacio, "apartamento")
        self.assertEqual(self.alojamiento.precio, Decimal("60.00"))
        self.assertEqual(self.alojamiento.capacidad, 2)

    def test_valores_por_defecto(self):
        alojamiento = Alojamiento.objects.create(
            propietario=self.user,
            titulo="Alojamiento con valores por defecto",
            descripcion="Descripción",
            precio=Decimal("40.00")
        )

        self.assertEqual(alojamiento.tipo_espacio, "apartamento")
        self.assertEqual(alojamiento.capacidad, 1)
        self.assertTrue(alojamiento.estado_publicacion)


class FotosAlojamientoModelTest(TestCase):

    def test_str_devuelve_foto_de_alojamiento(self):
        user = User.objects.create_user(
            username="propietario",
            password="ClaveSegura12345"
        )

        alojamiento = Alojamiento.objects.create(
            propietario=user,
            titulo="Casa con foto",
            descripcion="Descripción",
            precio=Decimal("80.00")
        )

        foto = FotosAlojamiento.objects.create(
            alojamiento=alojamiento,
            imagen="alojamientos/galeria/foto.jpg",
            es_principal=True
        )

        self.assertEqual(str(foto), "Foto de Casa con foto")