from django import forms
from mi_web.models import Usuario

class EditarPerfilForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ["nombre", "apellidos", "telefono", "biografia", "foto_perfil"]
        widgets = {
            "nombre": forms.TextInput(attrs={
                "class": "form-control rounded-4",
                "placeholder": "Introduce tu nombre"
            }),
            "apellidos": forms.TextInput(attrs={
                "class": "form-control rounded-4",
                "placeholder": "Introduce tus apellidos"
            }),
            "telefono": forms.TextInput(attrs={
                "class": "form-control rounded-4",
                "placeholder": "Introduce tu teléfono"
            }),
            "biografia": forms.Textarea(attrs={
                "class": "form-control rounded-4",
                "rows": 5,
                "placeholder": "Cuéntanos algo sobre ti..."
            }),
            "foto_perfil": forms.ClearableFileInput(attrs={
                "class": "form-control rounded-4"
            }),
        }