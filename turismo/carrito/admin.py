from django.contrib import admin
from .models import Carrito, ItemCarrito, Orden, DetalleOrden
# Register your models here.
admin.site.register(ItemCarrito)
admin.site.register(Carrito)
admin.site.register(Orden)
admin.site.register(DetalleOrden)
