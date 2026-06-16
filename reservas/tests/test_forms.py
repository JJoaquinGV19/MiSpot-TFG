from django.test import TestCase

from ..forms import ReservaForm, ValoracionForm


class ReservaFormTest(TestCase):

    def test_formulario_reserva_valido(self):
        data = {
            "fecha_inicio": "2026-06-10",
            "fecha_fin": "2026-06-12",
        }

        form = ReservaForm(data=data)

        self.assertTrue(form.is_valid())

    def test_formulario_reserva_invalido_sin_fecha_inicio(self):
        data = {
            "fecha_inicio": "",
            "fecha_fin": "2026-06-12",
        }

        form = ReservaForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("fecha_inicio", form.errors)

    def test_formulario_reserva_invalido_sin_fecha_fin(self):
        data = {
            "fecha_inicio": "2026-06-10",
            "fecha_fin": "",
        }

        form = ReservaForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("fecha_fin", form.errors)


class ValoracionFormTest(TestCase):

    def test_formulario_valoracion_valido(self):
        data = {
            "puntuacion": "4.5",
            "comentario": "Muy buen alojamiento."
        }

        form = ValoracionForm(data=data)

        self.assertTrue(form.is_valid())

    def test_formulario_valoracion_invalido_sin_comentario(self):
        data = {
            "puntuacion": "4.5",
            "comentario": ""
        }

        form = ValoracionForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("comentario", form.errors)

    def test_formulario_valoracion_invalido_puntuacion_fuera_de_rango(self):
        data = {
            "puntuacion": "6",
            "comentario": "Comentario de prueba."
        }

        form = ValoracionForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("puntuacion", form.errors)