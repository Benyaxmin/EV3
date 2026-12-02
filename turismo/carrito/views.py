from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse

from transbank.webpay.webpay_plus.transaction import Transaction
from transbank.common.options import WebpayOptions
from transbank.common.integration_commerce_codes import IntegrationCommerceCodes
from transbank.common.integration_api_keys import IntegrationApiKeys
from transbank.common.integration_type import IntegrationType

from .models import Carrito, ItemCarrito, Orden, DetalleOrden
from tours.models import Tour
from reservas.models import Reserva


def _carrito_del_usuario(request):
    """Devuelve el carrito del usuario, si no existe lo crea"""
    carrito, _ = Carrito.objects.get_or_create(usuario=request.user.perfil)
    return carrito


def _item_del_usuario(request, item_id):
    """Busca un item solo dentro del carrito del usuario actual"""
    return get_object_or_404(
        ItemCarrito,
        id=item_id,
        carrito__usuario=request.user.perfil,
    )


def _transaccion_webpay():
    """Configura Transbank Webpay Plus en ambiente de integración (pruebas)"""
    return Transaction(
        WebpayOptions(
            IntegrationCommerceCodes.WEBPAY_PLUS,
            IntegrationApiKeys.WEBPAY,
            IntegrationType.TEST,
        )
    )


# --- GESTIÓN DEL CARRITO ---

@login_required
def ver_carrito(request):
    carrito = _carrito_del_usuario(request)
    return render(
        request,
        'carrito/ver_carrito.html',
        {
            'items': carrito.itemcarrito_set.select_related('tour'),
            'total': carrito.total(),
        },
    )


@login_required
def agregar_al_carrito(request, tour_id):
    tour = get_object_or_404(Tour, id=tour_id)

    if tour.cupos <= 0:
        messages.warning(request, f'El tour "{tour.titulo}" no tiene cupos disponibles.')
        return redirect('tours:tour_card_list')

    carrito = _carrito_del_usuario(request)
    item, creado = ItemCarrito.objects.get_or_create(carrito=carrito, tour=tour)

    if not creado:
        if item.cantidad < tour.cupos:
            item.cantidad += 1
            item.save()
        else:
            messages.warning(request, f'Solo quedan {tour.cupos} cupos disponibles para "{tour.titulo}".')

    return redirect('carrito:ver_carrito')


@login_required
def incrementar_item(request, item_id):
    item = _item_del_usuario(request, item_id)
    if item.cantidad < item.tour.cupos:
        item.cantidad += 1
        item.save()
    else:
        messages.warning(request, f'No hay más cupos disponibles para "{item.tour.titulo}".')
    return redirect('carrito:ver_carrito')


@login_required
def disminuir_item(request, item_id):
    item = _item_del_usuario(request, item_id)
    if item.cantidad > 1:
        item.cantidad -= 1
        item.save()
    return redirect('carrito:ver_carrito')


@login_required
def eliminar_item(request, item_id):
    item = _item_del_usuario(request, item_id)
    item.delete()
    return redirect('carrito:ver_carrito')


# --- PAGO CON WEBPAY Y ÓRDENES ---

@login_required
def iniciar_pago(request):
    carrito = _carrito_del_usuario(request)
    items = carrito.itemcarrito_set.select_related('tour')

    if not items.exists():
        messages.warning(request, 'Tu carrito está vacío.')
        return redirect('carrito:ver_carrito')

    total = carrito.total()

    # Crear la orden en estado Pendiente
    orden = Orden.objects.create(
        usuario=request.user.perfil,
        total=total,
        estado='PEND',
    )

    for item in items:
        DetalleOrden.objects.create(
            orden=orden,
            tour=item.tour,
            cantidad=item.cantidad,
            precio_unitario=item.tour.precio,
        )

    buy_order = f'ORD-{orden.id}'
    session_id = f'SES-{request.user.id}-{orden.id}'
    return_url = request.build_absolute_uri(reverse('carrito:confirmar_pago'))

    tx = _transaccion_webpay()
    response = tx.create(buy_order, session_id, total, return_url)

    orden.token_ws = response['token']
    orden.save()

    return render(
        request,
        'carrito/redirigir_webpay.html',
        {
            'url': response['url'],
            'token': response['token'],
        },
    )


@login_required
def confirmar_pago(request):
    token = request.GET.get('token_ws') or request.POST.get('token_ws')

    # Si el usuario anuló la compra en el formulario de Webpay
    if not token:
        messages.error(request, 'La transacción fue anulada o cancelada en Webpay.')
        return render(request, 'carrito/pago_error.html')

    orden = get_object_or_404(Orden, token_ws=token, usuario=request.user.perfil)
    tx = _transaccion_webpay()
    response = tx.commit(token)

    if response.get('status') == 'AUTHORIZED' and response.get('response_code') == 0:
        orden.estado = 'PAGA'
        orden.codigo_autorizacion = response.get('authorization_code')
        orden.save()

        # Descontar cupos de los tours y generar las reservas confirmadas
        for detalle in orden.detalles.all():
            tour = detalle.tour
            if tour.cupos >= detalle.cantidad:
                tour.cupos -= detalle.cantidad
                tour.save()

            Reserva.objects.create(
                usuario=orden.usuario,
                tour=tour,
                orden=orden,
                cantidad_personas=detalle.cantidad,
                estado='ACT',
            )

        # Vaciar el carrito del usuario
        carrito = _carrito_del_usuario(request)
        carrito.itemcarrito_set.all().delete()

        messages.success(request, f'¡Pago aprobado! Orden #{orden.id} confirmada.')
        return render(request, 'carrito/pago_exito.html', {'orden': orden, 'respuesta': response})

    orden.estado = 'RECH'
    orden.save()
    messages.error(request, 'El pago fue rechazado por Webpay.')
    return render(request, 'carrito/pago_error.html', {'orden': orden})


@login_required
def mis_ordenes(request):
    """Usuario General: solo ve sus propias órdenes"""
    ordenes = Orden.objects.filter(usuario=request.user.perfil).order_by('-fecha')
    return render(request, 'carrito/mis_ordenes.html', {'ordenes': ordenes})


@login_required
def detalle_orden(request, orden_id):
    """Valida que un usuario no pueda ver órdenes de otros por URL directa (excepto Admin)"""
    if request.user.perfil.rol.nombre == 'Administrador' or request.user.is_superuser:
        orden = get_object_or_404(Orden, id=orden_id)
    else:
        orden = get_object_or_404(Orden, id=orden_id, usuario=request.user.perfil)

    return render(request, 'carrito/detalle_orden.html', {'orden': orden})


@login_required
def todas_las_ordenes(request):
    """Administrador: ve todas las órdenes del sistema"""
    if not (request.user.perfil.rol.nombre == 'Administrador' or request.user.is_superuser):
        messages.error(request, 'No tienes permisos para acceder a esta sección.')
        return redirect('tours:tour_card_list')

    ordenes = Orden.objects.select_related('usuario__user').order_by('-fecha')
    return render(request, 'carrito/todas_las_ordenes.html', {'ordenes': ordenes})