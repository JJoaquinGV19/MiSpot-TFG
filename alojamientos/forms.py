from django import forms
from .models import Alojamiento


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    def clean(self, data, initial=None):
        if not data:
            return []

        if not isinstance(data, (list, tuple)):
            data = [data]

        cleaned_files = []

        for file in data:
            cleaned_files.append(super().clean(file, initial))

        return cleaned_files


class AlojamientoForm(forms.ModelForm):
    imagenes = MultipleFileField(
        required=False,
        label="Fotos del alojamiento",
        widget=MultipleFileInput(attrs={
            "id": "id_imagenes",
            "class": "d-none",
            "accept": "image/*",
            "multiple": True
        })
    )

    class Meta:
        model = Alojamiento

        fields = [
            "titulo",
            "tipo_espacio",
            "precio",
            "capacidad",
            "direccion",
            "latitud",
            "longitud",
            "descripcion",
            "servicios_incluidos",
            "estado_publicacion",
        ]

        widgets = {
            "titulo": forms.TextInput(attrs={
                "class": "form-control rounded-3",
                "placeholder": "Ej: Apartamento moderno cerca de la playa"
            }),
            "tipo_espacio": forms.Select(attrs={
                "class": "form-select rounded-3"
            }),
            "precio": forms.NumberInput(attrs={
                "class": "form-control rounded-3",
                "placeholder": "Ej: 65.00",
                "step": "0.01",
                "min": "0"
            }),
            "capacidad": forms.NumberInput(attrs={
                "class": "form-control rounded-3",
                "placeholder": "Ej: 4",
                "min": "1"
            }),
            "direccion": forms.TextInput(attrs={
                "class": "form-control rounded-3",
                "placeholder": "Ej: Calle Gran Vía 25, Madrid, España"
            }),
            "latitud": forms.HiddenInput(),
            "longitud": forms.HiddenInput(),
            "descripcion": forms.Textarea(attrs={
                "class": "form-control rounded-3",
                "rows": 5,
                "placeholder": "Describe tu alojamiento, ubicación, ambiente, normas, etc."
            }),
            "servicios_incluidos": forms.CheckboxSelectMultiple(),
            "estado_publicacion": forms.CheckboxInput(attrs={
                "class": "form-check-input"
            }),
        }