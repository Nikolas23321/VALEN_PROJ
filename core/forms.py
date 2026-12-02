from django import forms
from .models import Casa

class CasaForm(forms.ModelForm):
    class Meta:
        model = Casa
        fields = [
            "numero",
            "titulo",
            "hospedes",
            "quartos",
            "localizacao",
            "descricao",
            "imagem",
            "ordem",
            "categoria",
            "destaque"
        ]