from django.shortcuts import render
from .models import Casa, Objetivo
from django.core.paginator import Paginator
from django.db.models import Max, Q

# Create your views here.

from .models import Casa, Categoria, Objetivo




def inicio(request):
    casas_destaque = Casa.objects.filter(em_destaque=True).select_related("categoria")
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