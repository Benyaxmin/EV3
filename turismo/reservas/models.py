from django.db import models
from usuarios.models import Perfil
from tours.models import Tour
from carrito.models import Orden

class Reserva(models.Model):
    ESTADOS = [
        ('ACT', 'Activa'),
        ('REAL', 'Realizada'),
        ('CANC', 'Cancelada'),
    ]
    usuario = models.ForeignKey(Perfil, on_delete=models.CASCADE, related_name='reservas', verbose_name='Turista')
    tour = models.ForeignKey(Tour, on_delete=models.PROTECT, related_name='reservas', verbose_name='Tour')
    orden = models.ForeignKey(Orden, on_delete=models.CASCADE, related_name='reservas', verbose_name='Orden Asociada')
    cantidad_personas = models.PositiveIntegerField(default=1, verbose_name='Cantidad de Personas')
    fecha_reserva = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Reserva')
    estado = models.CharField(max_length=4, choices=ESTADOS, default='ACT', verbose_name='Estado')

    def __str__(self):
        return f'Reserva #{self.id} - {self.usuario.user.username} -> {self.tour.titulo}'