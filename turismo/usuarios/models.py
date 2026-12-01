from django.db import models
from django.contrib.auth.models import User

def rol_general_default():
    rol, _ = Rol.objects.get_or_create(nombre='Usuario General')
    return rol.id

class Rol(models.Model):
    nombre = models.CharField(max_length=100, unique=True, verbose_name='Nombre del Rol')

    def __str__(self):
        return self.nombre

class Perfil(models.Model):
    rol = models.ForeignKey(Rol, on_delete=models.RESTRICT, default=rol_general_default, verbose_name='Rol')
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='Usuario')
    telefono = models.CharField(max_length=20, verbose_name='Teléfono', blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.rol.nombre}"