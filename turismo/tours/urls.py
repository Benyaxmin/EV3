from django.urls import path, include

from . import views

app_name = 'tours'

urlpatterns = [
    path('', views.listar_tours, name='listar_tours'),
    path('crear/', views.crear_tour, name='crear_tour'),
    path('<int:pk>/', views.detalle_tour, name='detalle_tour'),
    path('<int:pk>/editar/', views.editar_tour, name='editar_tour'),
    path('<int:pk>/eliminar/', views.eliminar_tour, name='eliminar_tour'),

    path('zonas/', views.listar_zonas, name='listar_zonas'),
    path('zonas/crear/', views.crear_zona, name='crear_zona'),
    path('zonas/<int:pk>/editar/', views.editar_zona, name='editar_zona'),
    path('zonas/<int:pk>/eliminar/', views.eliminar_zona, name='eliminar_zona'),

    path('guias/', views.listar_guias, name='listar_guias'),
    path('guias/crear/', views.crear_guia, name='crear_guia'),
    path('guias/<int:pk>/editar/', views.editar_guia, name='editar_guia'),
    path('guias/<int:pk>/eliminar/', views.eliminar_guia, name='eliminar_guia'),
]