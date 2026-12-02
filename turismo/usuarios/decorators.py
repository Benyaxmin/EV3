from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import Perfil


def rol_requerido(nombre_rol):
    def decorador(vista):
        @login_required(login_url="usuarios:iniciar_sesion")
        @wraps(vista)
        def comprobar_rol(request, *args, **kwargs):
            tiene_rol = Perfil.objects.filter(
                user=request.user,
                rol__nombre=nombre_rol,
            ).exists()

            if not tiene_rol:
                raise PermissionDenied

            return vista(request, *args, **kwargs)

        return comprobar_rol

    return decorador