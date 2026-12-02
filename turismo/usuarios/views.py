from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db import transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .decorators import rol_requerido
from .forms import CustomUserCreationForm
from .models import Perfil, Rol


def registrar_usuario(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                usuario = form.save()
                rol, _ = Rol.objects.get_or_create(nombre="Usuario General")
                Perfil.objects.create(user=usuario, rol=rol)

            return redirect("usuarios:iniciar_sesion")
    else:
        form = CustomUserCreationForm()

    return render(request, "usuarios/formulario.html", {
        "form": form,
        "titulo": "Crear cuenta",
    })


def iniciar_sesion(request):
    if request.user.is_authenticated:
        return redirect("usuarios:mi_cuenta")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            return redirect("usuarios:mi_cuenta")
    else:
        form = AuthenticationForm(request)

    return render(request, "usuarios/formulario.html", {
        "form": form,
        "titulo": "Iniciar sesión",
    })


@require_POST
def cerrar_sesion(request):
    logout(request)
    return redirect("usuarios:iniciar_sesion")


@login_required(login_url="usuarios:iniciar_sesion")
def mi_cuenta(request):
    return render(request, "usuarios/cuenta.html", {"titulo": "Mi cuenta"})


@rol_requerido("Administrador")
def panel_administrador(request):
    return render(request, "usuarios/cuenta.html", {
        "titulo": "Panel del administrador",
    })