"""Modulo 6 - Validacion de datos y esquemas de facturacion SAR y pagos."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

class ErrorFacturacion(Exception):
    """Error esperado de validacion o reglas de facturacion."""

@dataclass
class DatosPagoCliente:
    titular_tarjeta: str
    numero_tarjeta_raw: str
    ultimos_digitos: str
    banco_id: int | None
    marca_tarjeta_id: int | None
    tipo_tarjeta_id: int | None
    acepta_cargos: bool

@dataclass
class SolicitudCobroDeposito:
    id_contrato: int
    pago_cliente: DatosPagoCliente | None = None

@dataclass
class SolicitudEmisionFactura:
    id_contrato: int
    cai: str
    rango_autorizado: str
    fecha_limite_emision: str
    monto_seguros: Decimal
    monto_multas: Decimal
    motivo_multas: str
    accion_deposito: str  # "devolver" | "deducir"
    monto_deducido_deposito: Decimal
    observacion_deposito: str
    marcar_pagado: bool
    pago_cliente: DatosPagoCliente | None = None

def _parsear_decimal(valor_raw, campo_nombre):
    texto = (valor_raw or "0").strip().replace(",", ".")
    if texto == "":
        return Decimal("0.00")
    try:
        monto = Decimal(texto)
    except InvalidOperation:
        raise ErrorFacturacion(f"El valor de '{campo_nombre}' no es numérico válido.")
    if monto < Decimal("0.00"):
        raise ErrorFacturacion(f"'{campo_nombre}' no puede ser negativo.")
    return monto

def _parsear_entero_opcional(valor_raw):
    txt = (valor_raw or "").strip()
    if not txt:
        return None
    try:
        val = int(txt)
        return val if val > 0 else None
    except ValueError:
        return None

def leer_pago_cliente(form) -> DatosPagoCliente:
    titular = (form.get("titular_tarjeta") or "").strip()
    numero_raw = "".join(ch for ch in (form.get("numero_tarjeta") or "") if ch.isdigit())
    ultimos = (form.get("ultimos_digitos") or "").strip()
    if len(numero_raw) >= 4:
        ultimos = numero_raw[-4:]

    acepta = form.get("acepta_cargos") == "1"

    if len(titular) < 3:
        raise ErrorFacturacion("Ingresa el nombre del titular de la tarjeta.")
    if len(numero_raw) < 12 and not (len(ultimos) == 4 and ultimos.isdigit()):
        raise ErrorFacturacion("Ingresa un número de tarjeta válido (mínimo 12 dígitos) o los últimos 4 dígitos.")
    if not acepta:
        raise ErrorFacturacion("Debes confirmar los datos y autorizar el cobro.")

    return DatosPagoCliente(
        titular_tarjeta=titular,
        numero_tarjeta_raw=numero_raw,
        ultimos_digitos=ultimos,
        banco_id=_parsear_entero_opcional(form.get("id_banco")),
        marca_tarjeta_id=_parsear_entero_opcional(form.get("id_marca_tarjeta")),
        tipo_tarjeta_id=_parsear_entero_opcional(form.get("id_tipo_tarjeta")),
        acepta_cargos=acepta,
    )

def leer_solicitud_deposito(id_contrato: int, form, es_cliente: bool = False) -> SolicitudCobroDeposito:
    pago_cliente = leer_pago_cliente(form) if es_cliente else None
    return SolicitudCobroDeposito(
        id_contrato=id_contrato,
        pago_cliente=pago_cliente,
    )

def leer_solicitud_factura(id_contrato: int, form, es_cliente: bool = False) -> SolicitudEmisionFactura:
    cai = (form.get("cai") or "8F4A2C-91E0B3-44D719-7C2E8A-10B5F4-92").strip().upper()
    if not cai:
        raise ErrorFacturacion("Ingresa el CAI autorizado.")

    rango_autorizado = (form.get("rango_autorizado") or "000-001-01-00000001 al 000-001-01-00005000").strip()
    fecha_limite_emision = (form.get("fecha_limite_emision") or "2027-12-31").strip()

    monto_seguros = _parsear_decimal(form.get("monto_seguros"), "Seguros")
    monto_multas = _parsear_decimal(form.get("monto_multas"), "Multas")
    motivo_multas = (form.get("motivo_multas") or "").strip()

    accion_deposito = (form.get("accion_deposito") or "devolver").strip().lower()
    if accion_deposito not in ("devolver", "deducir"):
        raise ErrorFacturacion("Selecciona una acción válida para el depósito de garantía.")

    monto_deducido = _parsear_decimal(
        form.get("monto_deducido_deposito"), "Deducción del depósito"
    )
    observacion_deposito = (form.get("observacion_deposito") or "").strip()
    marcar_pagado = True if es_cliente else (form.get("marcar_pagado") == "1")
    pago_cliente = leer_pago_cliente(form) if es_cliente else None

    return SolicitudEmisionFactura(
        id_contrato=id_contrato,
        cai=cai,
        rango_autorizado=rango_autorizado,
        fecha_limite_emision=fecha_limite_emision,
        monto_seguros=monto_seguros,
        monto_multas=monto_multas,
        motivo_multas=motivo_multas,
        accion_deposito=accion_deposito,
        monto_deducido_deposito=monto_deducido,
        observacion_deposito=observacion_deposito,
        marcar_pagado=marcar_pagado,
        pago_cliente=pago_cliente,
    )