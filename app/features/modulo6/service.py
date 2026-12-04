"""Modulo 6 - Cobro de deposito (Borrador -> Activo), calculos SAR y cierre (Activo -> Finalizado)."""

from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from app.core.database import get_connection
from .schemas import ErrorFacturacion, SolicitudCobroDeposito, SolicitudEmisionFactura

TASA_ISV = Decimal("0.15")
CENTAVO = Decimal("0.01")
CAI_POR_DEFECTO = "8F4A2C-91E0B3-44D719-7C2E8A-10B5F4-92"
RANGO_POR_DEFECTO = "000-001-01-00000001 al 000-001-01-00005000"
FECHA_LIMITE_POR_DEFECTO = "2027-12-31"


def redondear_dinero(valor) -> Decimal:
    return Decimal(str(valor)).quantize(CENTAVO, rounding=ROUND_HALF_UP)


def formatear_correlativo_sar(secuencia: int, establecim="000", pto_emision="001", tipo_doc="01") -> str:
    numero = max(1, int(secuencia))
    return f"{establecim}-{pto_emision}-{tipo_doc}-{numero:08d}"


def _numero_a_letras_hnl(monto: Decimal) -> str:
    entero = int(monto.to_integral_value(rounding=ROUND_HALF_UP))
    centavos = int(((monto - Decimal(entero)) * 100).to_integral_value(rounding=ROUND_HALF_UP))
    return f"{entero} CON {centavos:02d}/100 LEMPIRAS"


def obtener_catalogos_tarjeta():
    conexion = get_connection()
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT id_Banco, nombre_Banco FROM Bancos_Emisores ORDER BY nombre_Banco")
            bancos = cursor.fetchall()
            cursor.execute("SELECT id_Marca_Tarjeta, nombre_Marca_Tarjeta FROM Marcas_Tarjeta ORDER BY nombre_Marca_Tarjeta")
            marcas = cursor.fetchall()
            cursor.execute("SELECT id_Tipo_Tarjeta, nombre_Tipo_Tarjeta FROM Tipos_Tarjeta ORDER BY nombre_Tipo_Tarjeta")
            tipos = cursor.fetchall()
            return {"bancos": bancos, "marcas": marcas, "tipos": tipos}
    finally:
        conexion.close()


def obtener_datos_contrato_facturacion(cursor, id_contrato: int):
    cursor.execute(
        """
        SELECT
            ct.id_Contrato,
            ct.id_Empleado,
            ct.fecha_Inicio,
            ct.fecha_Fin_Estimada,
            ct.monto_Subtotal,
            ct.deposito_garantia,
            ec.nombre_Estado_Contrato AS estado_contrato,
            cl.id_Cliente,
            cl.rtn,
            COALESCE(cl.es_Exonerado, 0) AS es_Exonerado,
            CONCAT_WS(' ', cl.primer_Nombre, cl.segundo_Nombre,
                      cl.primer_Apellido, cl.segundo_Apellido) AS cliente_nombre,
            v.placa,
            CONCAT_WS(' ', ma.nombre_Marca, mo.nombre_Modelo, ve.nombre_Version) AS vehiculo_nombre
        FROM Contratos ct
        JOIN Estados_Contrato ec ON ec.id_Estado_Contrato = ct.id_Estado_Contrato
        JOIN Clientes cl ON cl.id_Cliente = ct.id_Cliente
        JOIN Vehiculos v ON v.id_Vehiculo = ct.id_Vehiculo
        JOIN Versiones ve ON ve.id_Version = v.id_Version
        JOIN Modelos mo ON mo.id_Modelo = ve.id_Modelo
        JOIN Marcas ma ON ma.id_Marca = mo.id_Marca
        WHERE ct.id_Contrato = %s
        """,
        (id_contrato,),
    )
    return cursor.fetchone()


def _obtener_factura_existente(cursor, id_contrato: int):
    cursor.execute(
        """
        SELECT *
          FROM Facturas
         WHERE id_Contrato = %s
         ORDER BY id_Factura DESC
         LIMIT 1
        """,
        (id_contrato,),
    )
    return cursor.fetchone()


def _deposito_ya_cobrado(cursor, id_contrato: int) -> bool:
    cursor.execute(
        """
        SELECT COUNT(*) AS total
          FROM Pagos p
          JOIN Facturas f ON f.id_Factura = p.id_Factura
         WHERE f.id_Contrato = %s
           AND f.numero_Factura LIKE 'DEP-%%'
        """,
        (id_contrato,),
    )
    fila = cursor.fetchone()
    return bool(fila and int(fila["total"]) > 0)


def _siguiente_correlativo(cursor) -> str:
    cursor.execute(
        """
        SELECT numero_Factura
          FROM Facturas
         WHERE numero_Factura LIKE '000-001-01-%%'
         ORDER BY numero_Factura DESC
         LIMIT 1
        """
    )
    fila_corr = cursor.fetchone()
    if fila_corr and fila_corr.get("numero_Factura"):
        parte_seq = str(fila_corr["numero_Factura"]).split("-")[-1]
        if parte_seq.isdigit():
            return formatear_correlativo_sar(int(parte_seq) + 1)

    cursor.execute("SELECT COALESCE(MAX(id_Factura), 0) + 1 AS sig FROM Facturas")
    fila_id = cursor.fetchone()
    sig = int(fila_id["sig"]) if fila_id and fila_id.get("sig") else 1
    return formatear_correlativo_sar(sig)


def calcular_desglose_factura(
    alquiler_base,
    seguros,
    multas,
    deposito_garantia,
    es_exonerado: bool,
    accion_deposito: str = "devolver",
    monto_deducido_deposito=Decimal("0.00"),
):
    alquiler = redondear_dinero(alquiler_base)
    seguros_m = redondear_dinero(seguros)
    multas_m = redondear_dinero(multas)
    deposito_total = redondear_dinero(deposito_garantia)

    base_gravada = redondear_dinero(alquiler + seguros_m)
    if es_exonerado:
        subtotal_gravado = Decimal("0.00")
        subtotal_exonerado = base_gravada
        isv_monto = Decimal("0.00")
    else:
        subtotal_gravado = base_gravada
        subtotal_exonerado = Decimal("0.00")
        isv_monto = redondear_dinero(base_gravada * TASA_ISV)

    total_factura = redondear_dinero(base_gravada + isv_monto + multas_m)

    if accion_deposito == "devolver":
        deduccion = Decimal("0.00")
        devolucion = deposito_total
    else:
        deduccion = redondear_dinero(monto_deducido_deposito)
        if deduccion > deposito_total:
            raise ErrorFacturacion(
                f"La deducción (L. {deduccion:.2f}) no puede superar el depósito de garantía (L. {deposito_total:.2f})."
            )
        devolucion = redondear_dinero(deposito_total - deduccion)

    return {
        "alquiler_base": alquiler,
        "seguros": seguros_m,
        "base_gravada": base_gravada,
        "subtotal_gravado": subtotal_gravado,
        "subtotal_exonerado": subtotal_exonerado,
        "multas": multas_m,
        "isv_15": isv_monto,
        "exonerado": bool(es_exonerado),
        "total_factura": total_factura,
        "deposito_total": deposito_total,
        "accion_deposito": accion_deposito,
        "deduccion_deposito": deduccion,
        "devolucion_deposito": devolucion,
    }


def listar_contratos_facturacion():
    conexion = get_connection()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    ct.id_Contrato,
                    ct.fecha_Inicio,
                    ct.fecha_Fin_Estimada,
                    ct.monto_Subtotal,
                    ct.deposito_garantia,
                    ec.nombre_Estado_Contrato AS estado_contrato,
                    CONCAT_WS(' ', cl.primer_Nombre, cl.primer_Apellido) AS cliente_nombre,
                    cl.rtn,
                    v.placa
                FROM Contratos ct
                JOIN Estados_Contrato ec ON ec.id_Estado_Contrato = ct.id_Estado_Contrato
                JOIN Clientes cl ON cl.id_Cliente = ct.id_Cliente
                JOIN Vehiculos v ON v.id_Vehiculo = ct.id_Vehiculo
                ORDER BY ct.id_Contrato DESC
                """
            )
            return cursor.fetchall()
    finally:
        conexion.close()


def _registrar_tarjeta_y_pago(cursor, id_cliente: int, id_factura: int, monto_pagado: Decimal, pago_cli):
    marca_tiempo = datetime.now().strftime("%Y%m%d%H%M%S")
    id_tarjeta = None

    if pago_cli is not None:
        id_banco = pago_cli.banco_id
        id_marca = pago_cli.marca_tarjeta_id
        id_tipo = pago_cli.tipo_tarjeta_id

        if id_banco is None:
            cursor.execute("SELECT id_Banco FROM Bancos_Emisores ORDER BY id_Banco ASC LIMIT 1")
            b = cursor.fetchone()
            id_banco = b["id_Banco"] if b else None
        if id_marca is None:
            cursor.execute("SELECT id_Marca_Tarjeta FROM Marcas_Tarjeta ORDER BY id_Marca_Tarjeta ASC LIMIT 1")
            m = cursor.fetchone()
            id_marca = m["id_Marca_Tarjeta"] if m else None
        if id_tipo is None:
            cursor.execute("SELECT id_Tipo_Tarjeta FROM Tipos_Tarjeta ORDER BY id_Tipo_Tarjeta ASC LIMIT 1")
            t = cursor.fetchone()
            id_tipo = t["id_Tipo_Tarjeta"] if t else None

        if id_banco and id_marca and id_tipo and pago_cli.ultimos_digitos:
            token_simple = f"TOK-{id_cliente}-{id_factura}-{marca_tiempo}"
            cursor.execute(
                """
                INSERT INTO Tarjetas_Cliente (
                    id_Cliente, id_Banco, id_Marca_Tarjeta, id_Tipo_Tarjeta,
                    token_Pasarela, ultimos_Digitos, es_Principal
                ) VALUES (%s, %s, %s, %s, %s, %s, 0)
                """,
                (
                    id_cliente,
                    id_banco,
                    id_marca,
                    id_tipo,
                    token_simple,
                    pago_cli.ultimos_digitos,
                ),
            )
            id_tarjeta = cursor.lastrowid

    cursor.execute("SELECT id_Metodo_Pago FROM Metodos_Pago ORDER BY id_Metodo_Pago ASC LIMIT 1")
    mp = cursor.fetchone()
    if mp is not None and monto_pagado > Decimal("0.00"):
        ref_tx = f"PAG-{id_factura}-{marca_tiempo}"
        cursor.execute(
            """
            INSERT INTO Pagos (
                id_Factura, id_Tarjeta, id_Metodo_Pago, monto_Pagado, referencia_Transaccion
            ) VALUES (%s, %s, %s, %s, %s)
            """,
            (id_factura, id_tarjeta, mp["id_Metodo_Pago"], monto_pagado, ref_tx),
        )


def cobrar_deposito_garantia(solicitud: SolicitudCobroDeposito, id_usuario: int):
    """Cobra únicamente el depósito de garantía cuando el contrato está en Borrador y lo pasa a Activo."""
    conexion = get_connection()
    try:
        conexion.begin()
        with conexion.cursor() as cursor:
            contrato = obtener_datos_contrato_facturacion(cursor, solicitud.id_contrato)
            if contrato is None:
                raise ErrorFacturacion("El contrato indicado no existe.")

            if contrato["estado_contrato"] != "Borrador":
                raise ErrorFacturacion(
                    f"Solo se puede cobrar el depósito de garantía en contratos en estado Borrador (actual: {contrato['estado_contrato']})."
                )

            deposito = redondear_dinero(contrato["deposito_garantia"])
            cursor.execute(
                "SELECT id_Empleado FROM Empleados WHERE id_Usuario = %s LIMIT 1",
                (id_usuario,),
            )
            emp = cursor.fetchone()
            id_empleado = emp["id_Empleado"] if emp else contrato["id_Empleado"]

            marca_tiempo = datetime.now().strftime("%Y%m%d%H%M%S")
            ref_dep = f"DEP-{solicitud.id_contrato}-{marca_tiempo}"

            cursor.execute(
                """
                INSERT INTO Facturas (
                    id_Empleado, id_Contrato, cai, numero_Factura,
                    rango_Autorizado, fecha_Limite_Emision,
                    subtotal_Gravado, subtotal_Exento, subtotal_Exonerado,
                    porcentaje_Descuento_Aplicado, monto_Descuento,
                    isv, total_Pagar, total_En_Letras, estado_Factura
                ) VALUES (%s, %s, %s, %s, %s, %s, 0.00, %s, 0.00, 0.00, 0.00, 0.00, %s, %s, 1)
                """,
                (
                    id_empleado,
                    solicitud.id_contrato,
                    CAI_POR_DEFECTO,
                    ref_dep[:25],
                    RANGO_POR_DEFECTO,
                    FECHA_LIMITE_POR_DEFECTO,
                    deposito,
                    deposito,
                    _numero_a_letras_hnl(deposito),
                ),
            )
            id_factura_dep = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO Detalles_Factura (id_Factura, item, cantidad, precio_Unitario, subtotal)
                VALUES (%s, 'Depósito de garantía', 1, %s, %s)
                """,
                (id_factura_dep, deposito, deposito),
            )

            _registrar_tarjeta_y_pago(
                cursor=cursor,
                id_cliente=contrato["id_Cliente"],
                id_factura=id_factura_dep,
                monto_pagado=deposito,
                pago_cli=solicitud.pago_cliente,
            )

            cursor.execute(
                "SELECT id_Estado_Contrato FROM Estados_Contrato WHERE nombre_Estado_Contrato = %s",
                ("Activo",),
            )
            est_activo = cursor.fetchone()
            if est_activo is None:
                raise ErrorFacturacion("No existe el estado de contrato 'Activo' en la BD.")

            cursor.execute(
                "UPDATE Contratos SET id_Estado_Contrato = %s WHERE id_Contrato = %s",
                (est_activo["id_Estado_Contrato"], solicitud.id_contrato),
            )
            contrato["estado_contrato"] = "Activo"

        conexion.commit()
        return {"contrato": contrato, "deposito_cobrado": deposito}
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()


def obtener_vista_facturacion(id_contrato: int):
    conexion = get_connection()
    try:
        with conexion.cursor() as cursor:
            contrato = obtener_datos_contrato_facturacion(cursor, id_contrato)
            if contrato is None:
                return None

            estado = contrato["estado_contrato"]
            es_borrador = estado == "Borrador"
            esta_cancelado = estado == "Cancelado"
            esta_vencido = estado == "Vencido"
            ya_pagado = estado == "Finalizado"
            deposito_cobrado = _deposito_ya_cobrado(cursor, id_contrato)

            factura_bd = None if es_borrador else _obtener_factura_existente(cursor, id_contrato)
            correlativo_sugerido = (
                factura_bd.get("numero_Factura")
                if factura_bd and factura_bd.get("numero_Factura")
                else _siguiente_correlativo(cursor)
            )
            cai_valor = (
                factura_bd.get("cai")
                if factura_bd and factura_bd.get("cai")
                else CAI_POR_DEFECTO
            )

            seguros_inicial = Decimal("0.00")
            multas_inicial = Decimal("0.00")
            if factura_bd:
                cursor.execute(
                    "SELECT item, subtotal FROM Detalles_Factura WHERE id_Factura = %s",
                    (factura_bd["id_Factura"],),
                )
                for det in cursor.fetchall():
                    if det["item"] == "Seguros":
                        seguros_inicial = redondear_dinero(det["subtotal"])
                    elif det["item"].startswith("Multas"):
                        multas_inicial = redondear_dinero(det["subtotal"])

            desglose = calcular_desglose_factura(
                alquiler_base=contrato["monto_Subtotal"],
                seguros=seguros_inicial,
                multas=multas_inicial,
                deposito_garantia=contrato["deposito_garantia"],
                es_exonerado=bool(contrato["es_Exonerado"]),
                accion_deposito="devolver",
                monto_deducido_deposito=Decimal("0.00"),
            )

            return {
                "contrato": contrato,
                "factura": factura_bd,
                "es_borrador": es_borrador,
                "deposito_cobrado": deposito_cobrado,
                "esta_cancelado": esta_cancelado,
                "esta_vencido": esta_vencido,
                "ya_pagado": ya_pagado,
                "cai": cai_valor,
                "rango_autorizado": factura_bd.get("rango_Autorizado") if factura_bd else RANGO_POR_DEFECTO,
                "fecha_limite_emision": str(factura_bd.get("fecha_Limite_Emision")) if factura_bd else FECHA_LIMITE_POR_DEFECTO,
                "correlativo_sar": correlativo_sugerido,
                "motivo_multas": "",
                "observacion_deposito": "",
                "desglose": desglose,
                "fecha_emision": datetime.now(),
            }
    finally:
        conexion.close()


def emitir_factura_legal(solicitud: SolicitudEmisionFactura, id_usuario: int):
    conexion = get_connection()
    try:
        conexion.begin()
        with conexion.cursor() as cursor:
            contrato = obtener_datos_contrato_facturacion(cursor, solicitud.id_contrato)
            if contrato is None:
                raise ErrorFacturacion("El contrato indicado no existe.")

            estado_actual = contrato["estado_contrato"]
            if estado_actual in ("Cancelado", "Vencido"):
                raise ErrorFacturacion(
                    f"No se puede facturar ni realizar cobros sobre un contrato en estado {estado_actual}."
                )

            if estado_actual == "Borrador":
                raise ErrorFacturacion(
                    "El contrato está en Borrador: primero debes cobrar el depósito de garantía para pasarlo a Activo."
                )

            if estado_actual == "Finalizado":
                raise ErrorFacturacion(
                    "Este contrato ya está Finalizado y facturado."
                )

            desglose = calcular_desglose_factura(
                alquiler_base=contrato["monto_Subtotal"],
                seguros=solicitud.monto_seguros,
                multas=solicitud.monto_multas,
                deposito_garantia=contrato["deposito_garantia"],
                es_exonerado=bool(contrato["es_Exonerado"]),
                accion_deposito=solicitud.accion_deposito,
                monto_deducido_deposito=solicitud.monto_deducido_deposito,
            )

            cursor.execute(
                "SELECT id_Empleado FROM Empleados WHERE id_Usuario = %s LIMIT 1",
                (id_usuario,),
            )
            emp = cursor.fetchone()
            id_empleado = emp["id_Empleado"] if emp else contrato["id_Empleado"]

            correlativo = _siguiente_correlativo(cursor)
            total_letras = _numero_a_letras_hnl(desglose["total_factura"])

            cursor.execute(
                """
                INSERT INTO Facturas (
                    id_Empleado, id_Contrato, cai, numero_Factura,
                    rango_Autorizado, fecha_Limite_Emision,
                    subtotal_Gravado, subtotal_Exento, subtotal_Exonerado,
                    porcentaje_Descuento_Aplicado, monto_Descuento,
                    isv, total_Pagar, total_En_Letras, estado_Factura
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 0.00, 0.00, %s, %s, %s, 1)
                """,
                (
                    id_empleado,
                    solicitud.id_contrato,
                    solicitud.cai,
                    correlativo,
                    solicitud.rango_autorizado,
                    solicitud.fecha_limite_emision,
                    desglose["subtotal_gravado"],
                    Decimal("0.00"),
                    desglose["subtotal_exonerado"],
                    desglose["isv_15"],
                    desglose["total_factura"],
                    total_letras,
                ),
            )
            id_factura = cursor.lastrowid

            items = [("Alquiler base", desglose["alquiler_base"])]
            if desglose["seguros"] > Decimal("0.00"):
                items.append(("Seguros", desglose["seguros"]))
            if desglose["multas"] > Decimal("0.00"):
                desc_multa = f"Multas ({solicitud.motivo_multas})" if solicitud.motivo_multas else "Multas"
                items.append((desc_multa[:150], desglose["multas"]))

            for nombre_item, sub_item in items:
                cursor.execute(
                    """
                    INSERT INTO Detalles_Factura (id_Factura, item, cantidad, precio_Unitario, subtotal)
                    VALUES (%s, %s, 1, %s, %s)
                    """,
                    (id_factura, nombre_item, sub_item, sub_item),
                )

            if solicitud.marcar_pagado:
                _registrar_tarjeta_y_pago(
                    cursor=cursor,
                    id_cliente=contrato["id_Cliente"],
                    id_factura=id_factura,
                    monto_pagado=desglose["total_factura"],
                    pago_cli=solicitud.pago_cliente,
                )
                cursor.execute(
                    "SELECT id_Estado_Contrato FROM Estados_Contrato WHERE nombre_Estado_Contrato = %s",
                    ("Finalizado",),
                )
                est_fin = cursor.fetchone()
                if est_fin is not None:
                    cursor.execute(
                        "UPDATE Contratos SET id_Estado_Contrato = %s WHERE id_Contrato = %s",
                        (est_fin["id_Estado_Contrato"], solicitud.id_contrato),
                    )
                    contrato["estado_contrato"] = "Finalizado"

        conexion.commit()
        return {
            "contrato": contrato,
            "es_borrador": False,
            "deposito_cobrado": True,
            "esta_cancelado": False,
            "esta_vencido": False,
            "ya_pagado": bool(solicitud.marcar_pagado),
            "cai": solicitud.cai,
            "rango_autorizado": solicitud.rango_autorizado,
            "fecha_limite_emision": solicitud.fecha_limite_emision,
            "correlativo_sar": correlativo,
            "motivo_multas": solicitud.motivo_multas,
            "observacion_deposito": solicitud.observacion_deposito,
            "desglose": desglose,
            "guardada_en_bd": True,
            "emitida_por_usuario": id_usuario,
            "fecha_emision": datetime.now(),
        }
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()