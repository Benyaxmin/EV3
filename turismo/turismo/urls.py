from django.contrib import admin
from django.urls import include, path
from django.shortcuts import redirect

urlpatterns = [
    path('', lambda request: redirect('tours:listar_tours')),
    path('admin/', admin.site.urls),
    path('usuarios/', include('usuarios.urls')),
    path('tours/', include('tours.urls')),
    path('carrito/', include('carrito.urls')),
    path('reservas/', include('reservas.urls')),
]