from django import forms

from .models import Comentario, Guia, Tour, ZonaTuristica


class ZonaTuristicaForm(forms.ModelForm):
    class Meta:
        model = ZonaTuristica
        fields = ['nombre', 'sector', 'descripcion']


class GuiaForm(forms.ModelForm):
    class Meta:
        model = Guia
        fields = ['user', 'nombre', 'apellido', 'especialidad']


class TourForm(forms.ModelForm):
    class Meta:
        model = Tour
        fields = [
            'codigo', 'titulo', 'descripcion', 'fecha_actividad',
            'duracion_horas', 'precio', 'cupos', 'zona', 'guia',
        ]
        widgets = {
            'fecha_actividad': forms.DateInput(
                format='%Y-%m-%d', attrs={'type': 'date'}
            ),
        }


class ComentarioForm(forms.ModelForm):
    class Meta:
        model = Comentario
        fields = ['texto']