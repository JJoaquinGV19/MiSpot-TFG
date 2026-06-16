from django import forms
from .models import Mensaje


class MensajeForm(forms.ModelForm):
    class Meta:
        model = Mensaje
        fields = ["contenido"]
        widgets = {
            "contenido": forms.Textarea(attrs={
                "class": "form-control rounded-4",
                "rows": 2,
                "placeholder": "Escribe un mensaje...",
                "required": True
            })
        }
        labels = {
            "contenido": ""
        }