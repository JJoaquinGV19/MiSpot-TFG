from django.test import TestCase

from ..forms import RegistroUsuarioForm, AtencionClienteForm


class RegistroUsuarioFormTest(TestCase):

    def test_formulario_registro_valido(self):
        data = {
            "username": "maria",
            "email": "maria@test.com",
            "password1": "ClaveSegura12345",
            "password2": "ClaveSegura12345",
            "nombre": "María",
            "apellidos": "López",
            "telefono": "",
            "biografia": "Biografía de prueba",
        }

        form = RegistroUsuarioForm(data=data)

        self.assertTrue(form.is_valid())

    def test_formulario_registro_invalido_sin_email(self):
        data = {
            "username": "maria",
            "email": "",
            "password1": "ClaveSegura12345",
            "password2": "ClaveSegura12345",
            "nombre": "María",
            "apellidos": "López",
            "telefono": "",
            "biografia": "Biografía de prueba",
        }

        form = RegistroUsuarioForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_formulario_registro_invalido_passwords_distintas(self):
        data = {
            "username": "maria",
            "email": "maria@test.com",
            "password1": "ClaveSegura12345",
            "password2": "OtraClave12345",
            "nombre": "María",
            "apellidos": "López",
            "telefono": "",
            "biografia": "Biografía de prueba",
        }

        form = RegistroUsuarioForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("password2", form.errors)


class AtencionClienteFormTest(TestCase):

    def test_formulario_atencion_cliente_valido(self):
        data = {
            "nombre": "Pepe",
            "email": "pepe@test.com",
            "asunto": "Duda sobre la aplicación",
            "mensaje": "Tengo una duda sobre una reserva."
        }

        form = AtencionClienteForm(data=data)

        self.assertTrue(form.is_valid())

    def test_formulario_atencion_cliente_invalido_email_mal(self):
        data = {
            "nombre": "Pepe",
            "email": "correo-no-valido",
            "asunto": "Duda",
            "mensaje": "Tengo una duda."
        }

        form = AtencionClienteForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_formulario_atencion_cliente_invalido_sin_mensaje(self):
        data = {
            "nombre": "Pepe",
            "email": "pepe@test.com",
            "asunto": "Duda",
            "mensaje": ""
        }

        form = AtencionClienteForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("mensaje", form.errors)