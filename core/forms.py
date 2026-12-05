from django import forms
from .models import Casa, Reserva, Avaliacao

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
            "imagem_url",
            "ordem",
            "categoria",
            "destaque"
        ]

class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = [
            "data_entrada", "data_saida", "quantidade_hospedes",
            "nome_contato", "email_contato", "telefone_contato",
        ]
        widgets = {
            "data_entrada": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "data_saida": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

class AvaliacaoForm(forms.ModelForm):
    class Meta:
        model = Avaliacao
        fields = ["nota", "comentario"]