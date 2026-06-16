from django.test import TestCase

from ..forms import EditarPerfilForm


class EditarPerfilFormTest(TestCase):

    def test_formulario_editar_perfil_valido(self):
        data = {
            "nombre": "Pepe",
            "apellidos": "García",
            "telefono": "",
            "biografia": "Esta es mi biografía de prueba.",
        }

        form = EditarPerfilForm(data=data)

        self.assertTrue(form.is_valid())

    def test_formulario_editar_perfil_valido_con_telefono(self):
        data = {
            "nombre": "Pepe",
            "apellidos": "García",
            "telefono": "+34611111111",
            "biografia": "Biografía con teléfono.",
        }

        form = EditarPerfilForm(data=data)

        self.assertTrue(form.is_valid())

    def test_formulario_editar_perfil_invalido_nombre_demasiado_largo(self):
        data = {
            "nombre": "A" * 101,
            "apellidos": "García",
            "telefono": "",
            "biografia": "Biografía de prueba.",
        }

        form = EditarPerfilForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("nombre", form.errors)