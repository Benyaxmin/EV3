from django.urls import path
from . import views

app_name = 'carrito'

urlpatterns = [
    path('', views.ver_carrito, name='ver_carrito'),
    path('agregar/<int:tour_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('incrementar/<int:item_id>/', views.incrementar_item, name='incrementar_item'),
    path('disminuir/<int:item_id>/', views.disminuir_item, name='disminuir_item'),
    path('eliminar/<int:item_id>/', views.eliminar_item, name='eliminar_item'),
    path('pagar/', views.iniciar_pago, name='iniciar_pago'),
    path('confirmar/', views.confirmar_pago, name='confirmar_pago'),
    path('mis-ordenes/', views.mis_ordenes, name='mis_ordenes'),
    path('orden/<int:orden_id>/', views.detalle_orden, name='detalle_orden'),
    path('todas-las-ordenes/', views.todas_las_ordenes, name='todas_las_ordenes'),
]