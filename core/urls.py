from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='home'),
    path('casas/', views.casas, name='casas'),
    path('sobre/', views.sobre, name='sobre'),
    path("casas/nova/", views.casa_criar, name="casa_criar"),
    path("casas/<int:pk>/", views.casa_detalhe, name="casa_detalhe"),
    path("casas/<int:pk>/editar/", views.casa_editar, name="casa_editar"),
    path("casas/<int:pk>/excluir/", views.casa_excluir, name="casa_excluir"),
    path("casas/<int:pk>/reservar/", views.reserva_criar, name="reserva_criar"),
    path("minhas-reservas/", views.minhas_reservas, name="minhas_reservas"),
    path("reservas/<int:pk>/avaliar/", views.avaliar_reserva, name="avaliar_reserva"),
]