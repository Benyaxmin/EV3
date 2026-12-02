from django.urls import path
from . import views

app_name = "usuarios"

urlpatterns = [
    path("registro/", views.registrar_usuario, name="registro"),
    path("iniciar_sesion/", views.iniciar_sesion, name="iniciar_sesion"),
    path("cerrar_sesion/", views.cerrar_sesion, name="cerrar_sesion"),
    path("cuenta/", views.mi_cuenta, name="mi_cuenta"),
    path("panel/", views.panel_administrador, name="panel"),
]