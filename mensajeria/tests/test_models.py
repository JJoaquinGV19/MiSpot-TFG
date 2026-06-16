from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from alojamientos.models import Alojamiento
from ..models import Conversacion, Mensaje


class ConversacionModelTest(TestCase):

    def setUp(self):
        self.usuario1 = User.objects.create_user(
            username="usuario1",
            password="ClaveSegura12345"
        )

        self.usuario2 = User.objects.create_user(
            username="usuario2",
            password="ClaveSegura12345"
        )

        self.alojamiento = Alojamiento.objects.create(
            propietario=self.usuario1,
            titulo="Apartamento de prueba",
            tipo_espacio="apartamento",
            descripcion="Descripción de prueba",
            precio=Decimal("60.00"),
            capacidad=2
        )

    def test_str_devuelve_texto_con_usuarios(self):
        conversacion = Conversacion.objects.create(
            usuario1=self.usuario1,
            usuario2=self.usuario2,
            alojamiento=self.alojamiento
        )

        self.assertEqual(
            str(conversacion),
            "Conversación entre usuario1 y usuario2"
        )

    def test_otro_usuario_devuelve_el_otro_participante(self):
        conversacion = Conversacion.objects.create(
            usuario1=self.usuario1,
            usuario2=self.usuario2,
            alojamiento=self.alojamiento
        )

        self.assertEqual(
            conversacion.otro_usuario(self.usuario1),
            self.usuario2
        )

    def test_no_permite_conversacion_con_uno_mismo(self):
        with self.assertRaises(ValidationError):
            Conversacion.objects.create(
                usuario1=self.usuario1,
                usuario2=self.usuario1,
                alojamiento=self.alojamiento
            )


class MensajeModelTest(TestCase):

    def setUp(self):
        self.usuario1 = User.objects.create_user(
            username="usuario1",
            password="ClaveSegura12345"
        )

        self.usuario2 = User.objects.create_user(
            username="usuario2",
            password="ClaveSegura12345"
        )

        self.usuario3 = User.objects.create_user(
            username="usuario3",
            password="ClaveSegura12345"
        )

        self.alojamiento = Alojamiento.objects.create(
            propietario=self.usuario1,
            titulo="Apartamento de prueba",
            tipo_espacio="apartamento",
            descripcion="Descripción de prueba",
            precio=Decimal("60.00"),
            capacidad=2
        )

        self.conversacion = Conversacion.objects.create(
            usuario1=self.usuario1,
            usuario2=self.usuario2,
            alojamiento=self.alojamiento
        )

    def test_str_devuelve_emisor(self):
        mensaje = Mensaje.objects.create(
            conversacion=self.conversacion,
            emisor=self.usuario1,
            contenido="Hola, estoy interesado en el alojamiento."
        )

        self.assertEqual(str(mensaje), "Mensaje de usuario1")

    def test_mensaje_se_crea_correctamente(self):
        mensaje = Mensaje.objects.create(
            conversacion=self.conversacion,
            emisor=self.usuario1,
            contenido="Hola."
        )

        self.assertEqual(mensaje.conversacion, self.conversacion)
        self.assertEqual(mensaje.emisor, self.usuario1)
        self.assertEqual(mensaje.contenido, "Hola.")
        self.assertFalse(mensaje.leido)

    def test_no_permite_mensaje_de_usuario_que_no_participa(self):
        with self.assertRaises(ValidationError):
            Mensaje.objects.create(
                conversacion=self.conversacion,
                emisor=self.usuario3,
                contenido="No debería poder escribir aquí."
            )