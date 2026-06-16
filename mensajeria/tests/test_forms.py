from django.test import TestCase

from ..forms import MensajeForm


class MensajeFormTest(TestCase):

    def test_formulario_mensaje_valido(self):
        data = {
            "contenido": "Hola, me interesa este alojamiento."
        }

        form = MensajeForm(data=data)

        self.assertTrue(form.is_valid())

    def test_formulario_mensaje_invalido_sin_contenido(self):
        data = {
            "contenido": ""
        }

        form = MensajeForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("contenido", form.errors)