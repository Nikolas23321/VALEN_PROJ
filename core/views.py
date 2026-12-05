import calendar
from datetime import date, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Max, ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from usuarios.permissions import usuario_editor
from .forms import CasaForm, ReservaForm, AvaliacaoForm
from .models import Casa, Categoria, Objetivo, Reserva

def inicio(request):
    casas_destaque = Casa.objects.select_related("categoria").filter(destaque=True)[:3]
    objetivos = Objetivo.objects.all()
    quantidade_casas = Casa.objects.count()
    maior_capacidade = Casa.objects.aggregate(maior=Max("hospedes"))["maior"] or 0

    return render(
        request,
        "core/home.html",
        {
            "casas_destaque": casas_destaque,
            "objetivos": objetivos,
            "quantidade_casas": quantidade_casas,
            "maior_capacidade": maior_capacidade,
        },
    )

def casas(request):
    queryset = Casa.objects.select_related("categoria").all()

    busca = request.GET.get("q", "").strip()
    categoria_id = request.GET.get("categoria", "").strip()
    hospedes_min = request.GET.get("hospedes", "").strip()

    if busca:
        queryset = queryset.filter(
            Q(titulo__icontains=busca)
            | Q(localizacao__icontains=busca)
            | Q(descricao__icontains=busca)
        )

    if categoria_id.isdigit():
        queryset = queryset.filter(categoria_id=int(categoria_id))

    if hospedes_min.isdigit():
        queryset = queryset.filter(hospedes__gte=int(hospedes_min))

    paginator = Paginator(queryset, 4)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    categorias = Categoria.objects.order_by("nome")

    return render(
        request,
        "core/casas.html",
        {
            "casas": page_obj,
            "page_obj": page_obj,
            "categorias": categorias,
            "busca": busca,
            "categoria_selecionada": categoria_id,
            "hospedes_min": hospedes_min,
        },
    )

def sobre(request):
    objetivos = Objetivo.objects.all()
    return render(request, "core/sobre.html", {"objetivos": objetivos})

def casa_detalhe(request, pk):
    casa = get_object_or_404(Casa.objects.select_related("categoria"), pk=pk)
    return render(request, "core/casa_detalhe.html", {"casa": casa})

@login_required
@user_passes_test(usuario_editor)
def casa_criar(request):
    if request.method == "POST":
        form = CasaForm(request.POST, request.FILES)
        if form.is_valid():
            casa = form.save()
            messages.success(request, f'Casa "{casa}" cadastrada com sucesso!')
            return redirect("casas")
    else:
        form = CasaForm()

    return render(
        request,
        "core/casa_form.html",
        {
            "form": form,
            "acao": "Cadastrar",
        },
    )

@login_required
@user_passes_test(usuario_editor)
def casa_editar(request, pk):
    casa = get_object_or_404(Casa, pk=pk)

    if request.method == "POST":
        form = CasaForm(request.POST, request.FILES, instance=casa)
        if form.is_valid():
            form.save()
            messages.success(request, f'Casa "{casa}" atualizada com sucesso!')
            return redirect("casas")
    else:
        form = CasaForm(instance=casa)

    return render(
        request,
        "core/casa_form.html",
        {
            "form": form,
            "casa": casa,
            "acao": "Salvar alterações",
        },
    )

@login_required
@user_passes_test(usuario_editor)
def casa_excluir(request, pk):
    casa = get_object_or_404(Casa, pk=pk)

    if request.method == "POST":
        nome_casa = str(casa)
        try:
            casa.delete()
        except ProtectedError:
            messages.error(request, f'Casa "{nome_casa}" tem reservas e não pode ser excluída.')
        else:
            messages.success(request, f'Casa "{nome_casa}" excluída com sucesso!')
        return redirect("casas")

    return render(
        request,
        "core/casa_confirmar_exclusao.html",
        {"casa": casa},
    )

def montar_calendario(casa, quantidade=3):
    hoje = timezone.localdate()
    ocupados = set()
    for reserva in casa.reservas.exclude(status=Reserva.CANCELADA).filter(data_saida__gt=hoje):
        dia = reserva.data_entrada
        while dia < reserva.data_saida:  # o dia da saída fica livre
            ocupados.add(dia)
            dia += timedelta(days=1)

    meses = []
    ano, mes = hoje.year, hoje.month
    for _ in range(quantidade):
        semanas = [
            [{"numero": d.day, "do_mes": d.month == mes, "ocupado": d in ocupados} for d in semana]
            for semana in calendar.Calendar(firstweekday=6).monthdatescalendar(ano, mes)
        ]
        meses.append({"inicio": date(ano, mes, 1), "semanas": semanas})
        ano, mes = (ano + 1, 1) if mes == 12 else (ano, mes + 1)
    return meses

@login_required
def reserva_criar(request, pk):
    casa = get_object_or_404(Casa, pk=pk)
    reserva = Reserva(casa=casa, usuario=request.user)

    if request.method == "POST":
        form = ReservaForm(request.POST, instance=reserva)
        if form.is_valid():
            form.save()
            messages.success(request, f'Reserva da casa "{casa}" registrada!')
            return redirect("minhas_reservas")
    else:
        form = ReservaForm(
            instance=reserva,
            initial={
                "nome_contato": request.user.get_full_name(),
                "email_contato": request.user.email,
            },
        )

    return render(
        request,
        "core/reserva_form.html",
        {"form": form, "casa": casa, "meses": montar_calendario(casa)},
    )

@login_required
def minhas_reservas(request):
    reservas = request.user.reservas.select_related("casa")
    return render(request, "core/minhas_reservas.html", {"reservas": reservas})

@login_required
def avaliar_reserva(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk, usuario=request.user)

    if reserva.status == Reserva.CANCELADA or reserva.data_saida > timezone.localdate():
        messages.error(request, "Só é possível avaliar uma estadia já encerrada.")
        return redirect("minhas_reservas")
    if hasattr(reserva, "avaliacao"):
        messages.error(request, "Esta estadia já foi avaliada.")
        return redirect("minhas_reservas")

    if request.method == "POST":
        form = AvaliacaoForm(request.POST)
        if form.is_valid():
            avaliacao = form.save(commit=False)
            avaliacao.reserva = reserva
            avaliacao.save()
            messages.success(request, "Avaliação registrada!")
            return redirect("minhas_reservas")
    else:
        form = AvaliacaoForm()

    return render(request, "core/avaliacao_form.html", {"form": form, "reserva": reserva})