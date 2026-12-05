from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

# Datos de la autorizacion de facturación (SAR)
CAI_POR_DEFECTO = "8F4A2C-91E0B3-44D719-7C2E8A-10B5F4-92"
RANGO_AUTORIZADO = "000-001-01-00000001 al 000-001-01-00005000"
FECHA_LIMITE_EMISION = "2027-12-31"


class ErrorFacturacion(Exception):
    """Error de facturacion"""


@dataclass
class DatosTarjeta:
    # Solo se guardan los últimos 4 digitos
    ultimos_digitos: str
    banco_id: int | None
    marca_tarjeta_id: int | None
    tipo_tarjeta_id: int | None


@dataclass
class SolicitudCobroDeposito:
    id_contrato: int
    tarjeta: DatosTarjeta | None = None


@dataclass
class SolicitudEmisionFactura:
    id_contrato: int
    cai: str
    monto_seguros: Decimal
    monto_multas: Decimal
    motivo_multas: str
    accion_deposito: str
    monto_deducido_deposito: Decimal
    observacion_deposito: str
    marcar_pagado: bool


def _leer_decimal(valor, campo):
    texto = (valor or "0").strip().replace(",", ".") or "0"
    try:
        monto = Decimal(texto)
    except InvalidOperation:
        raise ErrorFacturacion(f"El valor de '{campo}' no es un número válido.")
    if monto < 0:
        raise ErrorFacturacion(f"'{campo}' no puede ser negativo.")
    return monto


def _leer_id(valor):
    texto = (valor or "").strip()
    return int(texto) if texto.isdigit() else None


def leer_tarjeta(form):
    titular = (form.get("titular_tarjeta") or "").strip()
    numero = "".join(ch for ch in (form.get("numero_tarjeta") or "") if ch.isdigit())

    if len(titular) < 3:
        raise ErrorFacturacion("Ingresa el nombre del titular de la tarjeta.")
    if len(numero) < 12:
        raise ErrorFacturacion("Ingresa un número de tarjeta válido (mínimo 12 dígitos).")
    if form.get("acepta_cargos") != "1":
        raise ErrorFacturacion("Debes confirmar los datos y autorizar el cobro.")

    return DatosTarjeta(
        ultimos_digitos=numero[-4:],
        banco_id=_leer_id(form.get("id_banco")),
        marca_tarjeta_id=_leer_id(form.get("id_marca_tarjeta")),
        tipo_tarjeta_id=_leer_id(form.get("id_tipo_tarjeta")),
    )


def leer_solicitud_deposito(id_contrato, form, es_cliente=False):
    # El cliente paga con tarjeta, si lo cobra un empleado se registra en efectivo
    return SolicitudCobroDeposito(id_contrato=id_contrato, tarjeta=leer_tarjeta(form) if es_cliente else None)


def leer_solicitud_factura(id_contrato, form):
    accion_deposito = (form.get("accion_deposito") or "devolver").strip().lower()
    if accion_deposito not in ("devolver", "deducir"):
        raise ErrorFacturacion("Selecciona una acción válida para el depósito de garantía.")

    return SolicitudEmisionFactura(
        id_contrato=id_contrato,
        cai=(form.get("cai") or CAI_POR_DEFECTO).strip().upper(),
        monto_seguros=_leer_decimal(form.get("monto_seguros"), "Seguros"),
        monto_multas=_leer_decimal(form.get("monto_multas"), "Multas"),
        motivo_multas=(form.get("motivo_multas") or "").strip(),
        accion_deposito=accion_deposito,
        monto_deducido_deposito=_leer_decimal(form.get("monto_deducido_deposito"), "Deducción del depósito"),
        observacion_deposito=(form.get("observacion_deposito") or "").strip(),
        marcar_pagado=form.get("marcar_pagado") == "1",
    )