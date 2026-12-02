from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class UsuarioForm(UserCreationForm):
    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "password1",
            "password2",
        ]
        labels = {
            "username": "Usuário",
            "first_name": "Nome",
            "last_name": "Sobrenome",
            "email": "E-mail",
            "password1": "Senha",
            "password2": "Confirmação de senha",
        }
        help_texts = {
            "username": "Obrigatório. Até 150 caracteres. Apenas letras, números e @/./+/-/_.",
            "password1": "Mínimo de 8 caracteres, não pode ser totalmente numérica nem muito comum.",
            "password2": "Digite a mesma senha novamente para confirmação.",
        }