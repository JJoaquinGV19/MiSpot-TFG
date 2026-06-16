from django import forms
from .models import Reserva, Valoracion


class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ['fecha_inicio', 'fecha_fin']

        widgets = {
            'fecha_inicio': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'fecha_fin': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
        }


class ValoracionForm(forms.ModelForm):
    puntuacion = forms.FloatField(
        min_value=1.0,
        max_value=5.0,
        required=True,
        widget=forms.HiddenInput(attrs={
            "id": "id_puntuacion"
        })
    )

    comentario = forms.CharField(
        widget=forms.Textarea(attrs={
            "class": "form-control rounded-3",
            "rows": 4,
            "placeholder": "Escribe aquí tu reseña sobre el alojamiento..."
        })
    )

    class Meta:
        model = Valoracion
        fields = [
            "puntuacion",
            "comentario",
        ]