from django.contrib.auth.models import User
from django.db import models
from usuarios.models import Perfil


class ZonaTuristica(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    sector = models.CharField(max_length=100, blank=True)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.nombre


class Guia(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'perfil__rol__nombre': 'Guía'},
    )
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    especialidad = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return f'{self.nombre} {self.apellido}'


class Tour(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    fecha_actividad = models.DateField()
    duracion_horas = models.PositiveIntegerField(default=3)
    precio = models.PositiveIntegerField(default=0)
    cupos = models.PositiveIntegerField(default=0)

    zona = models.ForeignKey(ZonaTuristica, on_delete=models.PROTECT)
    guia = models.ForeignKey(Guia, on_delete=models.PROTECT)

    def __str__(self):
        return self.titulo


class Comentario(models.Model):
    tour = models.ForeignKey(
        Tour, on_delete=models.CASCADE, related_name='comentarios'
    )
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    texto = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.usuario.username} - {self.tour.titulo}'
