from django.contrib.auth import views as auth_views
from django.urls import path
from .views import cadastrar_usuario

urlpatterns = [
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="usuarios/login.html"),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("cadastro/", cadastrar_usuario, name="cadastrar_usuario"),
]