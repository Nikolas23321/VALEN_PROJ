from django.contrib import messages
from django.shortcuts import redirect, render
from .forms import UsuarioForm


def cadastrar_usuario(request):
    if request.method == "POST":
        form = UsuarioForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Conta criada com sucesso!")
            return redirect("login")
    else:
        form = UsuarioForm()

    return render(request, "usuarios/cadastro.html", {"form": form})