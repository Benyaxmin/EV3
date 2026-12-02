from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from usuarios.decorators import rol_requerido
from .models import Reserva


@login_required(login_url='usuarios:iniciar_sesion')
def mis_reservas(request):
    """Usuario General: visualiza únicamente sus propias reservas"""
    reservas = (
        Reserva.objects.filter(usuario=request.user.perfil)
        .select_related('tour', 'tour__zona', 'tour__guia', 'orden')
        .order_by('-id')
    )
    return render(
        request,
        'reservas/lista_reservas.html',
        {
            'titulo': 'Mis Reservas',
            'reservas': reservas,
            'mostrar_cliente': False,
            'puede_cancelar': True,
        },
    )


@rol_requerido('Guía')
def reservas_guia(request):
    """Guía: visualiza las reservas realizadas en los tours asignados a él"""
    reservas = (
        Reserva.objects.filter(tour__guia__user=request.user)
        .select_related('usuario__user', 'tour', 'tour__zona', 'orden')
        .order_by('-id')
    )
    return render(
        request,
        'reservas/lista_reservas.html',
        {
            'titulo': 'Reservas de Mis Tours',
            'reservas': reservas,
            'mostrar_cliente': True,
            'puede_cancelar': False,
        },
    )


@rol_requerido('Administrador')
def todas_las_reservas(request):
    """Administrador: visualiza todas las reservas registradas en el sistema"""
    reservas = (
        Reserva.objects.select_related('usuario__user', 'tour', 'tour__zona', 'tour__guia', 'orden')
        .order_by('-id')
    )
    return render(
        request,
        'reservas/lista_reservas.html',
        {
            'titulo': 'Todas las Reservas (Administrador)',
            'reservas': reservas,
            'mostrar_cliente': True,
            'puede_cancelar': True,
        },
    )


@login_required(login_url='usuarios:iniciar_sesion')
def cancelar_reserva(request, reserva_id):
    """Cancela una reserva activa y devuelve los cupos al tour correspondiente"""
    es_admin = (
        getattr(getattr(request.user, 'perfil', None), 'rol', None)
        and request.user.perfil.rol.nombre == 'Administrador'
    ) or request.user.is_superuser

    if es_admin:
        reserva = get_object_or_404(Reserva, id=reserva_id)
    else:
        reserva = get_object_or_404(Reserva, id=reserva_id, usuario=request.user.perfil)

    if request.method == 'POST' and reserva.estado == 'ACT':
        reserva.estado = 'CANC'
        reserva.save()

        # Devolver los cupos al tour
        tour = reserva.tour
        tour.cupos += reserva.cantidad_personas
        tour.save()

        messages.success(request, f'Reserva #{reserva.id} cancelada y cupos devueltos al tour.')

    if es_admin:
        return redirect('reservas:todas_las_reservas')
    return redirect('reservas:mis_reservas')