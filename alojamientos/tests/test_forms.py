from django.test import TestCase

from ..forms import AlojamientoForm, MultipleFileField
from ..models import Servicio


class AlojamientoFormTest(TestCase):

    def setUp(self):
        self.servicio = Servicio.objects.create(
            nombre="WiFi",
            icono="fa-wifi"
        )

    def test_formulario_valido(self):
        data = {
            "titulo": "Apartamento moderno",
            "tipo_espacio": "apartamento",
            "precio": "65.00",
            "capacidad": 4,
            "direccion": "Calle Prueba 1",
            "latitud": "",
            "longitud": "",
            "descripcion": "Apartamento amplio y luminoso.",
            "servicios_incluidos": [self.servicio.id],
            "estado_publicacion": "on",
        }

        form = AlojamientoForm(data=data)

        self.assertTrue(form.is_valid())

    def test_formulario_invalido_sin_titulo(self):
        data = {
            "titulo": "",
            "tipo_espacio": "apartamento",
            "precio": "65.00",
            "capacidad": 4,
            "direccion": "Calle Prueba 1",
            "latitud": "",
            "longitud": "",
            "descripcion": "Apartamento amplio y luminoso.",
            "servicios_incluidos": [self.servicio.id],
            "estado_publicacion": "on",
        }

        form = AlojamientoForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("titulo", form.errors)

    def test_formulario_invalido_sin_precio(self):
        data = {
            "titulo": "Apartamento moderno",
            "tipo_espacio": "apartamento",
            "precio": "",
            "capacidad": 4,
            "direccion": "Calle Prueba 1",
            "latitud": "",
            "longitud": "",
            "descripcion": "Apartamento amplio y luminoso.",
            "servicios_incluidos": [self.servicio.id],
            "estado_publicacion": "on",
        }

        form = AlojamientoForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("precio", form.errors)

    def test_formulario_invalido_tipo_espacio_no_valido(self):
        data = {
            "titulo": "Apartamento moderno",
            "tipo_espacio": "castillo",
            "precio": "65.00",
            "capacidad": 4,
            "direccion": "Calle Prueba 1",
            "latitud": "",
            "longitud": "",
            "descripcion": "Apartamento amplio y luminoso.",
            "servicios_incluidos": [self.servicio.id],
            "estado_publicacion": "on",
        }

        form = AlojamientoForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("tipo_espacio", form.errors)

    def test_campo_imagenes_vacio_devuelve_lista_vacia(self):
        campo = MultipleFileField(required=False)

        resultado = campo.clean(None)

        self.assertEqual(resultado, [])