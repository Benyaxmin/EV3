from django.contrib import admin
from .models import ZonaTuristica, Tour, Guia, Comentario   

# Register your models here.
admin.site.register(ZonaTuristica)
admin.site.register(Tour)
admin.site.register(Guia)
admin.site.register(Comentario)