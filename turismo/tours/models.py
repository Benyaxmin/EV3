from django.db import models
from usuarios.models import Perfil

class ZonaTuristica(models.Model):
    nombre = models.CharField(max_length=120, verbose_name='Nombre', unique=True)
    sector = models.CharField(max_length=100, verbose_name='Sector / Comuna', blank=True)
    descripcion = models.TextField(verbose_name='Descripción', blank=True)

    def __str__(self):
        return self.nombre

class Guia(models.Model):
    # Relacion opcional a Perfil para que el guia pueda iniciar sesion y ver sus tours
    perfil = models.OneToOneField(
        Perfil,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='guia_turistico',
        verbose_name='Perfil de Usuario'
    )
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    apellido = models.CharField(max_length=100, verbose_name='Apellido')
    especialidad = models.CharField(max_length=120, verbose_name='Especialidad / Idiomas', blank=True)
    certificacion = models.CharField(max_length=100, verbose_name='N° Registro Sernatur / Certificación', blank=True)

    def __str__(self):
        return f'{self.nombre} {self.apellido}'

class Tour(models.Model):
    codigo = models.CharField(max_length=20, verbose_name='Código del Tour', unique=True)
    titulo = models.CharField(max_length=200, verbose_name='Título del Tour')
    descripcion = models.TextField(verbose_name='Descripción')
    duracion_horas = models.PositiveIntegerField(verbose_name='Duración (horas)', default=3)
    fecha_actividad = models.DateField(verbose_name='Fecha Programada')
    # Imagen opcional del tour
    imagen = models.ImageField(verbose_name='Imagen', blank=True, null=True, upload_to='tours')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creación')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Fecha de Actualización')

    # Relacion uno a muchos: PROTECT evita eliminar zona o guia si tienen tours asociados
    zona = models.ForeignKey(ZonaTuristica, on_delete=models.PROTECT, related_name='tours', verbose_name='Zona Turística')
    guia = models.ForeignKey(Guia, on_delete=models.PROTECT, related_name='tours', verbose_name='Guía Asignado')

    # Precio por persona y cupos disponibles (equivalente a precio y stock)
    precio = models.PositiveIntegerField(default=0, verbose_name='Precio por Persona')
    cupos = models.PositiveIntegerField(default=0, verbose_name='Cupos Disponibles')

    def __str__(self):
        return self.titulo

class Comentario(models.Model):
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='comentarios', verbose_name='Tour')
    usuario = models.ForeignKey(Perfil, on_delete=models.CASCADE, verbose_name='Usuario')
    texto = models.TextField(verbose_name='Comentario')
    calificacion = models.PositiveIntegerField(default=5, verbose_name='Calificación (1 a 5)')
    fecha = models.DateTimeField(auto_now_add=True, verbose_name='Fecha')

    def __str__(self):
        return f'Comentario de {self.usuario.user.username} en {self.tour.titulo}'