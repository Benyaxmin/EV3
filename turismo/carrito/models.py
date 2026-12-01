from django.db import models
from usuarios.models import Perfil
from tours.models import Tour

class Carrito(models.Model):
    usuario = models.OneToOneField(Perfil, on_delete=models.CASCADE, verbose_name='Usuario')
    creado = models.DateField(auto_now_add=True, verbose_name='Fecha de Creación')

    # Método para calcular el total del carrito
    def total(self):
        total = 0
        for item in self.itemcarrito_set.all():
            total += item.subtotal()
        return total

    def __str__(self):
        return f'Carrito de {self.usuario.user.username}'

class ItemCarrito(models.Model):
    carrito = models.ForeignKey(Carrito, on_delete=models.CASCADE, verbose_name='Carrito')
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, verbose_name='Tour')
    cantidad = models.PositiveIntegerField(default=1, verbose_name='Cantidad de Cupos')

    # Método para calcular el subtotal del item
    def subtotal(self):
        return self.cantidad * self.tour.precio

    def __str__(self):
        return f'{self.cantidad} cupo(s) x {self.tour.titulo}'

class Orden(models.Model):
    ESTADOS = [
        ('PEND', 'Pendiente'),
        ('PAGA', 'Pagada'),
        ('RECH', 'Rechazada / Anulada'),
    ]
    usuario = models.ForeignKey(Perfil, on_delete=models.CASCADE, verbose_name='Usuario')
    fecha = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Orden')
    total = models.PositiveIntegerField(default=0, verbose_name='Total Pagado')
    estado = models.CharField(max_length=4, choices=ESTADOS, default='PEND', verbose_name='Estado')
    token_ws = models.CharField(max_length=150, blank=True, null=True, verbose_name='Token Webpay')
    codigo_autorizacion = models.CharField(max_length=50, blank=True, null=True, verbose_name='Código Autorización')

    def __str__(self):
        return f'Orden #{self.id} - {self.usuario.user.username} ({self.get_estado_display()})'

class DetalleOrden(models.Model):
    orden = models.ForeignKey(Orden, on_delete=models.CASCADE, related_name='detalles', verbose_name='Orden')
    tour = models.ForeignKey(Tour, on_delete=models.PROTECT, verbose_name='Tour')
    cantidad = models.PositiveIntegerField(default=1, verbose_name='Cupos')
    precio_unitario = models.PositiveIntegerField(default=0, verbose_name='Precio Unitario')

    def subtotal(self):
        return self.cantidad * self.precio_unitario

    def __str__(self):
        return f'{self.cantidad} x {self.tour.titulo} (Orden #{self.orden.id})'