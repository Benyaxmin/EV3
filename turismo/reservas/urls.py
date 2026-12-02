from django.urls import path
from . import views

app_name = 'reservas'

urlpatterns = [
    path('mis-reservas/', views.mis_reservas, name='mis_reservas'),
    path('guia/', views.reservas_guia, name='reservas_guia'),
    path('todas/', views.todas_las_reservas, name='todas_las_reservas'),
    path('cancelar/<int:reserva_id>/', views.cancelar_reserva, name='cancelar_reserva'),
]