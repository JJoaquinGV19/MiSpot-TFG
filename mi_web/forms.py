from decimal import Decimal
from datetime import date
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from phonenumber_field.formfields import PhoneNumberField
from .models import Usuario


class RegistroUsuarioForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label="Correo electrónico"
    )
    nombre = forms.CharField(
        max_length=100,
        required=True,
        label="Nombre"
    )
    apellidos = forms.CharField(
        max_length=100,
        required=True,
        label="Apellidos"
    )
    telefono = PhoneNumberField(
        required=False,
        label="Teléfono"
    )
    biografia = forms.CharField(
        required=False,
        label="Biografía",
        widget=forms.Textarea
    )
    foto_perfil = forms.ImageField(
        required=False,
        label="Foto de perfil"
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password1",
            "password2",
            "nombre",
            "apellidos",
            "telefono",
            "biografia",
            "foto_perfil",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["username"].widget.attrs.update({
            "class": "form-control rounded-4",
            "placeholder": "Elige un nombre de usuario"
        })
        self.fields["email"].widget.attrs.update({
            "class": "form-control rounded-4",
            "placeholder": "Introduce tu correo electrónico"
        })
        self.fields["password1"].widget.attrs.update({
            "class": "form-control rounded-4",
            "placeholder": "Crea una contraseña"
        })
        self.fields["password2"].widget.attrs.update({
            "class": "form-control rounded-4",
            "placeholder": "Repite la contraseña"
        })
        self.fields["nombre"].widget.attrs.update({
            "class": "form-control rounded-4",
            "placeholder": "Introduce tu nombre"
        })
        self.fields["apellidos"].widget.attrs.update({
            "class": "form-control rounded-4",
            "placeholder": "Introduce tus apellidos"
        })
        self.fields["telefono"].widget.attrs.update({
            "class": "form-control rounded-4",
            "placeholder": "Introduce tu teléfono"
        })
        self.fields["biografia"].widget.attrs.update({
            "class": "form-control rounded-4",
            "placeholder": "Cuéntanos algo sobre ti...",
            "rows": 5
        })
        self.fields["foto_perfil"].widget.attrs.update({
            "class": "form-control rounded-4"
        })

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]

        if commit:
            user.save()
            Usuario.objects.create(
                user=user,
                nombre=self.cleaned_data["nombre"],
                apellidos=self.cleaned_data["apellidos"],
                telefono=self.cleaned_data.get("telefono"),
                biografia=self.cleaned_data.get("biografia", ""),
                foto_perfil=self.cleaned_data.get("foto_perfil"),
                fecha_registro=date.today(),
                valoracion_media=Decimal("0.00"),
            )

        return user
    
class AtencionClienteForm(forms.Form):
    nombre = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            "class": "form-control rounded-3",
            "placeholder": "Tu nombre"
        })
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            "class": "form-control rounded-3",
            "placeholder": "tuemail@ejemplo.com"
        })
    )

    asunto = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            "class": "form-control rounded-3",
            "placeholder": "Motivo de la consulta"
        })
    )

    mensaje = forms.CharField(
        widget=forms.Textarea(attrs={
            "class": "form-control rounded-3",
            "rows": 6,
            "placeholder": "Describe tu consulta o problema..."
        })
    )