from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from usuarios.decorators import rol_requerido

from .forms import ComentarioForm, GuiaForm, TourForm, ZonaTuristicaForm
from .models import Guia, Tour, ZonaTuristica


def nombre_rol(usuario):
    perfil = getattr(usuario, 'perfil', None)

    if perfil is not None:
        return perfil.rol.nombre

    return ''


def guardar_formulario(request, formulario, titulo, destino, objeto=None):
    datos = request.POST if request.method == 'POST' else None
    form = formulario(datos, instance=objeto)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect(destino)

    return render(request, 'tours/form.html', {
        'form': form,
        'titulo': titulo,
    })


def confirmar_eliminacion(request, objeto, destino):
    error = ''

    if request.method == 'POST':
        try:
            objeto.delete()
            return redirect(destino)
        except ProtectedError:
            error = 'No se puede eliminar porque tiene tours asociados.'

    return render(request, 'tours/confirm_delete.html', {
        'objeto': objeto,
        'destino': destino,
        'error': error,
    })


@rol_requerido('Administrador')
def listar_zonas(request):
    return render(request, 'tours/admin_list.html', {
        'titulo': 'Zonas turísticas',
        'objetos': ZonaTuristica.objects.order_by('nombre'),
        'ruta_crear': 'tours:crear_zona',
        'ruta_editar': 'tours:editar_zona',
        'ruta_eliminar': 'tours:eliminar_zona',
    })


@rol_requerido('Administrador')
def crear_zona(request):
    return guardar_formulario(
        request, ZonaTuristicaForm, 'Crear zona', 'tours:listar_zonas'
    )


@rol_requerido('Administrador')
def editar_zona(request, pk):
    zona = get_object_or_404(ZonaTuristica, pk=pk)
    return guardar_formulario(
        request, ZonaTuristicaForm, 'Editar zona', 'tours:listar_zonas', zona
    )


@rol_requerido('Administrador')
def eliminar_zona(request, pk):
    zona = get_object_or_404(ZonaTuristica, pk=pk)
    return confirmar_eliminacion(request, zona, 'tours:listar_zonas')


@rol_requerido('Administrador')
def listar_guias(request):
    return render(request, 'tours/admin_list.html', {
        'titulo': 'Guías',
        'objetos': Guia.objects.order_by('nombre', 'apellido'),
        'ruta_crear': 'tours:crear_guia',
        'ruta_editar': 'tours:editar_guia',
        'ruta_eliminar': 'tours:eliminar_guia',
    })


@rol_requerido('Administrador')
def crear_guia(request):
    return guardar_formulario(
        request, GuiaForm, 'Crear guía', 'tours:listar_guias'
    )


@rol_requerido('Administrador')
def editar_guia(request, pk):
    guia = get_object_or_404(Guia, pk=pk)
    return guardar_formulario(
        request, GuiaForm, 'Editar guía', 'tours:listar_guias', guia
    )


@rol_requerido('Administrador')
def eliminar_guia(request, pk):
    guia = get_object_or_404(Guia, pk=pk)
    return confirmar_eliminacion(request, guia, 'tours:listar_guias')


def listar_tours(request):
    return render(request, 'tours/tour_list.html', {
        'tours': Tour.objects.order_by('fecha_actividad'),
        'es_admin': nombre_rol(request.user) == 'Administrador',
    })


def detalle_tour(request, pk):
    tour = get_object_or_404(Tour, pk=pk)
    rol = nombre_rol(request.user)

    puede_comentar = rol == 'Usuario General'
    es_admin = rol == 'Administrador'
    es_guia_del_tour = rol == 'Guía' and tour.guia.user_id == request.user.pk

    if request.method == 'POST':
        if not puede_comentar:
            raise PermissionDenied

        form = ComentarioForm(request.POST)

        if form.is_valid():
            comentario = form.save(commit=False)
            comentario.tour = tour
            comentario.usuario = request.user
            comentario.save()
            return redirect('tours:detalle_tour', pk=tour.pk)
    else:
        form = ComentarioForm()

    return render(request, 'tours/tour_detail.html', {
        'tour': tour,
        'comentarios': tour.comentarios.order_by('-fecha'),
        'form': form,
        'puede_comentar': puede_comentar,
        'puede_editar': es_admin or es_guia_del_tour,
        'es_admin': es_admin,
    })


@rol_requerido('Administrador')
def crear_tour(request):
    return guardar_formulario(
        request, TourForm, 'Crear tour', 'tours:listar_tours'
    )


@login_required(login_url='usuarios:iniciar_sesion')
def editar_tour(request, pk):
    tour = get_object_or_404(Tour, pk=pk)
    rol = nombre_rol(request.user)

    if rol != 'Administrador':
        if rol != 'Guía' or tour.guia.user_id != request.user.pk:
            raise PermissionDenied

    datos = request.POST if request.method == 'POST' else None
    form = TourForm(datos, instance=tour)

    if rol == 'Guía':
        form.fields['guia'].disabled = True

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('tours:detalle_tour', pk=tour.pk)

    return render(request, 'tours/form.html', {
        'form': form,
        'titulo': 'Editar tour',
    })


@rol_requerido('Administrador')
def eliminar_tour(request, pk):
    tour = get_object_or_404(Tour, pk=pk)
    return confirmar_eliminacion(request, tour, 'tours:listar_tours')