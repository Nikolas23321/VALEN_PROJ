from django.contrib import admin
from .models import Casa, Categoria, Objetivo, Reserva, Avaliacao, Pagamento

@admin.register(Casa)
class CasaAdmin(admin.ModelAdmin):
    list_display = ('numero', 'titulo', 'localizacao', 'hospedes', 'quartos', 'categoria', 'ordem')
    search_fields = ('titulo', 'localizacao')
    list_filter = ('categoria',)


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'descricao')
    search_fields = ('nome',)


@admin.register(Objetivo)
class ObjetivoAdmin(admin.ModelAdmin):
    list_display = ('numero', 'titulo', 'ordem')
    search_fields = ('titulo',)

@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ('casa', 'usuario', 'data_entrada', 'data_saida', 'status')
    list_filter = ('status', 'casa')
    list_editable = ('status',)

@admin.register(Pagamento)
class PagamentoAdmin(admin.ModelAdmin):
    list_display = ('reserva', 'valor', 'forma', 'status', 'data_pagamento')
    list_filter = ('status', 'forma')

admin.site.register(Avaliacao)