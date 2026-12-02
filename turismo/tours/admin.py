from django.contrib import admin

from .models import Comentario, Guia, Tour, ZonaTuristica


admin.site.register(ZonaTuristica)
admin.site.register(Guia)
admin.site.register(Tour)
admin.site.register(Comentario)