from datetime import datetime
from decimal import Decimal
from app.core.database import fetch_all, get_connection
from app.core.dinero import TASA_ISV, numero_a_letras, redondear_dinero
from .schemas import CAI_POR_DEFECTO, FECHA_LIMITE_EMISION, RANGO_AUTORIZADO, ErrorFacturacion

CERO = Decimal("0.00")


def obtener_catalogos_tarjeta():
    return {
        "bancos": fetch_all("SELECT id_Banco, nombre_Banco FROM Bancos_Emisores ORDER BY nombre_Banco"),
        "marcas": fetch_all("SELECT id_Marca_Tarjeta, nombre_Marca_Tarjeta FROM Marcas_Tarjeta ORDER BY nombre_Marca_Tarjeta"),
        "tipos": fetch_all("SELECT id_Tipo_Tarjeta, nombre_Tipo_Tarjeta FROM Tipos_Tarjeta ORDER BY nombre_Tipo_Tarjeta"),
    }


def listar_contratos_facturacion():
    return fetch_all(
        """
        SELECT ct.id_Contrato, ct.fecha_Inicio, ct.fecha_Fin_Estimada, ct.monto_Subtotal, ct.deposito_garantia,
               ec.nombre_Estado_Contrato AS estado_contrato,
               CONCAT_WS(' ', cl.primer_Nombre, cl.primer_Apellido) AS cliente_nombre,
               cl.rtn, v.placa
        FROM Contratos ct
        JOIN Estados_Contrato ec ON ec.id_Estado_Contrato = ct.id_Estado_Contrato
        JOIN Clientes cl ON cl.id_Cliente = ct.id_Cliente
        JOIN Vehiculos v ON v.id_Vehiculo = ct.id_Vehiculo
        ORDER BY ct.id_Contrato DESC
        """
    )


def obtener_datos_contrato(cursor, id_contrato):
    cursor.execute(
        """
        SELECT
            ct.id_Contrato, ct.id_Empleado, ct.id_Vehiculo, ct.id_Sucursal_Devolucion_Prevista,
            ct.fecha_Inicio, ct.fecha_Fin_Estimada, ct.monto_Subtotal, ct.deposito_garantia,
            ec.nombre_Estado_Contrato AS estado_contrato,
            cl.id_Cliente, cl.rtn, cl.es_Exonerado,
            tc.porcentaje_Descuento,
            CONCAT_WS(' ', cl.primer_Nombre, cl.segundo_Nombre, cl.primer_Apellido, cl.segundo_Apellido) AS cliente_nombre,
            v.placa,
            CONCAT_WS(' ', ma.nombre_Marca, mo.nombre_Modelo, ve.nombre_Version) AS vehiculo_nombre
        FROM Contratos ct
        JOIN Estados_Contrato ec ON ec.id_Estado_Contrato = ct.id_Estado_Contrato
        JOIN Clientes cl ON cl.id_Cliente = ct.id_Cliente
        JOIN Tipos_Cliente tc ON tc.id_Tipo_Cliente = cl.id_Tipo_Cliente
        JOIN Vehiculos v ON v.id_Vehiculo = ct.id_Vehiculo
        JOIN Versiones ve ON ve.id_Version = v.id_Version
        JOIN Modelos mo ON mo.id_Modelo = ve.id_Modelo
        JOIN Marcas ma ON ma.id_Marca = mo.id_Marca
        WHERE ct.id_Contrato = %s
        """,
        (id_contrato,),
    )
    return cursor.fetchone()


def _factura_final(cursor, id_contrato):
    # La factura SAR del contrato (las de deposito empiezan con DEP-)
    cursor.execute(
        """
        SELECT * FROM Facturas
        WHERE id_Contrato = %s AND numero_Factura NOT LIKE 'DEP-%%'
        ORDER BY id_Factura DESC LIMIT 1
        """,
        (id_contrato,),
    )
    return cursor.fetchone()


def _deposito_ya_cobrado(cursor, id_contrato):
    cursor.execute(
        "SELECT 1 FROM Facturas WHERE id_Contrato = %s AND numero_Factura LIKE 'DEP-%%'",
        (id_contrato,),
    )
    return cursor.fetchone() is not None


def _siguiente_correlativo(cursor):
    cursor.execute(
        "SELECT MAX(numero_Factura) AS ultimo FROM Facturas WHERE numero_Factura LIKE '000-001-01-%%'"
    )
    ultimo = cursor.fetchone()["ultimo"]
    numero = int(ultimo.split("-")[-1]) + 1 if ultimo else 1
    return f"000-001-01-{numero:08d}"


def _id_por_nombre(cursor, tabla, columna_id, columna_nombre, nombre):
    cursor.execute(f"SELECT {columna_id} AS id FROM {tabla} WHERE {columna_nombre} = %s", (nombre,))
    fila = cursor.fetchone()
    if fila is None:
        raise ErrorFacturacion(f"No existe '{nombre}' en la tabla {tabla}.")
    return fila["id"]


def _id_empleado(cursor, id_usuario, id_empleado_contrato):
    # Si quien factura es un empleado queda a su nombre. Si no, a nombre del empleado del contrato
    cursor.execute("SELECT id_Empleado FROM Empleados WHERE id_Usuario = %s", (id_usuario,))
    fila = cursor.fetchone()
    return fila["id_Empleado"] if fila else id_empleado_contrato


def calcular_desglose_factura(contrato, seguros=CERO, multas=CERO, accion_deposito="devolver", deduccion=CERO):
    alquiler = redondear_dinero(contrato["monto_Subtotal"])
    seguros = redondear_dinero(seguros)
    multas = redondear_dinero(multas)
    deposito = redondear_dinero(contrato["deposito_garantia"])

    # Descuento según el tipo de cliente (Corporativo 10 %, Frecuente 5 %...), solo sobre el alquiler
    porcentaje = Decimal(str(contrato["porcentaje_Descuento"] or 0))
    descuento = redondear_dinero(alquiler * porcentaje / 100)

    # Alquiler y seguros pagan ISV (o quedan exonerados)
    base = alquiler - descuento + seguros
    if contrato["es_Exonerado"]:
        gravado, exonerado, isv = CERO, base, CERO
    else:
        gravado, exonerado, isv = base, CERO, redondear_dinero(base * TASA_ISV)
    total = redondear_dinero(base + isv + multas)

    deduccion = redondear_dinero(deduccion)
    if accion_deposito == "devolver" and deduccion > 0:
        raise ErrorFacturacion("No puedes ingresar un monto a deducir si seleccionaste 'Devolución íntegra del depósito'.")
    if deduccion > deposito:
        raise ErrorFacturacion(f"La deducción (L. {deduccion:.2f}) no puede superar el depósito de garantía (L. {deposito:.2f}).")

    return {
        "alquiler_base": alquiler,
        "porcentaje_descuento": porcentaje,
        "descuento": descuento,
        "seguros": seguros,
        "multas": multas,
        "subtotal_gravado": gravado,
        "subtotal_exonerado": exonerado,
        "isv_15": isv,
        "exonerado": bool(contrato["es_Exonerado"]),
        "total_a_cobrar": total,
        "deposito_total": deposito,
        "accion_deposito": accion_deposito,
        "deduccion_deposito": deduccion,
        "devolucion_deposito": deposito - deduccion,
    }


def _insertar_factura(cursor, id_empleado, id_contrato, cai, numero, gravado, exento, exonerado,
                      porcentaje, descuento, isv, total):
    cursor.execute(
        """
        INSERT INTO Facturas (
            id_Empleado, id_Contrato, cai, numero_Factura, rango_Autorizado, fecha_Limite_Emision,
            subtotal_Gravado, subtotal_Exento, subtotal_Exonerado,
            porcentaje_Descuento_Aplicado, monto_Descuento, isv, total_Pagar, total_En_Letras, estado_Factura
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 1)
        """,
        (id_empleado, id_contrato, cai, numero, RANGO_AUTORIZADO, FECHA_LIMITE_EMISION,
         gravado, exento, exonerado, porcentaje, descuento, isv, total, numero_a_letras(total)),
    )
    return cursor.lastrowid


def _registrar_pago(cursor, id_cliente, id_factura, monto, tarjeta=None):
    marca_tiempo = datetime.now().strftime("%Y%m%d%H%M%S")
    id_tarjeta = None
    if tarjeta is not None:
        cursor.execute(
            """
            INSERT INTO Tarjetas_Cliente (id_Cliente, id_Banco, id_Marca_Tarjeta, id_Tipo_Tarjeta, token_Pasarela, ultimos_Digitos, es_Principal)
            VALUES (%s, %s, %s, %s, %s, %s, 0)
            """,
            (id_cliente, tarjeta.banco_id, tarjeta.marca_tarjeta_id, tarjeta.tipo_tarjeta_id,
             f"TOK-{id_cliente}-{id_factura}-{marca_tiempo}", tarjeta.ultimos_digitos),
        )
        id_tarjeta = cursor.lastrowid

    metodo = "Tarjeta" if tarjeta is not None else "Efectivo"
    id_metodo = _id_por_nombre(cursor, "Metodos_Pago", "id_Metodo_Pago", "nombre_Metodo_Pago", metodo)
    cursor.execute(
        "INSERT INTO Pagos (id_Factura, id_Tarjeta, id_Metodo_Pago, monto_Pagado, referencia_Transaccion) VALUES (%s, %s, %s, %s, %s)",
        (id_factura, id_tarjeta, id_metodo, monto, f"PAG-{id_factura}-{marca_tiempo}"),
    )


def cobrar_deposito_garantia(solicitud, id_usuario):
    conexion = get_connection()
    try:
        conexion.begin()
        with conexion.cursor() as cursor:
            contrato = obtener_datos_contrato(cursor, solicitud.id_contrato)
            if contrato is None:
                raise ErrorFacturacion("El contrato indicado no existe.")
            if contrato["estado_contrato"] != "Borrador":
                raise ErrorFacturacion(
                    f"Solo se cobra el depósito en contratos en Borrador (estado actual: {contrato['estado_contrato']})."
                )

            # El deposito se registra como un comprobante aparte con número DEP- (no es una venta)
            deposito = redondear_dinero(contrato["deposito_garantia"])
            numero = f"DEP-{solicitud.id_contrato}-{datetime.now():%Y%m%d%H%M%S}"
            id_factura = _insertar_factura(
                cursor, _id_empleado(cursor, id_usuario, contrato["id_Empleado"]), solicitud.id_contrato,
                CAI_POR_DEFECTO, numero, CERO, deposito, CERO, CERO, CERO, CERO, deposito,
            )
            cursor.execute(
                "INSERT INTO Detalles_Factura (id_Factura, item, cantidad, precio_Unitario, subtotal) VALUES (%s, 'Depósito de garantía', 1, %s, %s)",
                (id_factura, deposito, deposito),
            )
            _registrar_pago(cursor, contrato["id_Cliente"], id_factura, deposito, solicitud.tarjeta)

            # Contrato pasa a Activo y el vehículo queda Alquilado
            id_activo = _id_por_nombre(cursor, "Estados_Contrato", "id_Estado_Contrato", "nombre_Estado_Contrato", "Activo")
            cursor.execute("UPDATE Contratos SET id_Estado_Contrato = %s WHERE id_Contrato = %s", (id_activo, solicitud.id_contrato))
            id_alquilado = _id_por_nombre(cursor, "Estados_Vehiculo", "id_Estado", "nombre_Estado", "Alquilado")
            cursor.execute("UPDATE Vehiculos SET id_Estado = %s WHERE id_Vehiculo = %s", (id_alquilado, contrato["id_Vehiculo"]))
        conexion.commit()
        return deposito
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()


def obtener_vista_facturacion(id_contrato):
    conexion = get_connection()
    try:
        with conexion.cursor() as cursor:
            contrato = obtener_datos_contrato(cursor, id_contrato)
            if contrato is None:
                return None

            factura = _factura_final(cursor, id_contrato)
            seguros, multas = CERO, CERO
            if factura:
                # Si ya hay factura, se recuperan seguros y multas de sus detalles
                cursor.execute("SELECT item, subtotal FROM Detalles_Factura WHERE id_Factura = %s", (factura["id_Factura"],))
                for detalle in cursor.fetchall():
                    if detalle["item"] == "Seguros":
                        seguros = detalle["subtotal"]
                    elif detalle["item"].startswith("Multas"):
                        multas = detalle["subtotal"]

            estado = contrato["estado_contrato"]
            return {
                "contrato": contrato,
                "factura": factura,
                "es_borrador": estado == "Borrador",
                "esta_cancelado": estado == "Cancelado",
                "esta_vencido": estado == "Vencido",
                "ya_pagado": estado == "Finalizado",
                "deposito_cobrado": _deposito_ya_cobrado(cursor, id_contrato),
                "cai": factura["cai"] if factura else CAI_POR_DEFECTO,
                "correlativo_sar": factura["numero_Factura"] if factura else _siguiente_correlativo(cursor),
                "motivo_multas": "",
                "observacion_deposito": "",
                "desglose": calcular_desglose_factura(contrato, seguros, multas),
                "fecha_emision": factura["fecha_Emision"] if factura else datetime.now(),
            }
    finally:
        conexion.close()


def emitir_factura_legal(solicitud, id_usuario):
    conexion = get_connection()
    try:
        conexion.begin()
        with conexion.cursor() as cursor:
            contrato = obtener_datos_contrato(cursor, solicitud.id_contrato)
            if contrato is None:
                raise ErrorFacturacion("El contrato indicado no existe.")

            estado = contrato["estado_contrato"]
            if estado == "Borrador":
                raise ErrorFacturacion("El contrato está en Borrador: primero se cobra el depósito de garantía.")
            if estado != "Activo":
                raise ErrorFacturacion(f"No se puede facturar un contrato en estado {estado}.")
            if datetime.now() < contrato["fecha_Inicio"]:
                raise ErrorFacturacion("No se puede emitir la factura final antes de la fecha de inicio del contrato.")

            desglose = calcular_desglose_factura(
                contrato, solicitud.monto_seguros, solicitud.monto_multas,
                solicitud.accion_deposito, solicitud.monto_deducido_deposito,
            )
            correlativo = _siguiente_correlativo(cursor)
            id_factura = _insertar_factura(
                cursor, _id_empleado(cursor, id_usuario, contrato["id_Empleado"]), solicitud.id_contrato,
                solicitud.cai, correlativo,
                desglose["subtotal_gravado"], desglose["multas"], desglose["subtotal_exonerado"],
                desglose["porcentaje_descuento"], desglose["descuento"], desglose["isv_15"], desglose["total_a_cobrar"],
            )

            items = [("Alquiler base", desglose["alquiler_base"])]
            if desglose["seguros"] > 0:
                items.append(("Seguros", desglose["seguros"]))
            if desglose["multas"] > 0:
                motivo = f"Multas ({solicitud.motivo_multas})" if solicitud.motivo_multas else "Multas"
                items.append((motivo[:150], desglose["multas"]))
            for item, monto in items:
                cursor.execute(
                    "INSERT INTO Detalles_Factura (id_Factura, item, cantidad, precio_Unitario, subtotal) VALUES (%s, %s, 1, %s, %s)",
                    (id_factura, item, monto, monto),
                )

            if solicitud.marcar_pagado:
                _registrar_pago(cursor, contrato["id_Cliente"], id_factura, desglose["total_a_cobrar"])
                _cerrar_contrato(cursor, contrato)
                contrato["estado_contrato"] = "Finalizado"
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()

    return {
        "contrato": contrato,
        "es_borrador": False,
        "deposito_cobrado": True,
        "esta_cancelado": False,
        "esta_vencido": False,
        "ya_pagado": solicitud.marcar_pagado,
        "cai": solicitud.cai,
        "correlativo_sar": correlativo,
        "motivo_multas": solicitud.motivo_multas,
        "observacion_deposito": solicitud.observacion_deposito,
        "desglose": desglose,
        "fecha_emision": datetime.now(),
    }


def _cerrar_contrato(cursor, contrato):
    # Registra la devolución con fecha real, sucursal y kilometraje (si ya hay inspección de Retorno)
    cursor.execute(
        """
        SELECT i.kilometraje
        FROM Inspecciones i
        JOIN Tipos_Inspeccion ti ON ti.id_Tipo_Inspeccion = i.id_Tipo_Inspeccion
        WHERE i.id_Contrato = %s AND ti.nombre_Tipo_Inspeccion = 'Retorno'
        """,
        (contrato["id_Contrato"],),
    )
    retorno = cursor.fetchone()
    km_llegada = retorno["kilometraje"] if retorno else None

    id_finalizado = _id_por_nombre(cursor, "Estados_Contrato", "id_Estado_Contrato", "nombre_Estado_Contrato", "Finalizado")
    cursor.execute(
        """
        UPDATE Contratos
        SET id_Estado_Contrato = %s, fecha_Devolucion_Real = NOW(),
            id_Sucursal_Devolucion_Real = id_Sucursal_Devolucion_Prevista, kilometraje_Llegada = %s
        WHERE id_Contrato = %s
        """,
        (id_finalizado, km_llegada, contrato["id_Contrato"]),
    )

    # El vehiculo vuelve a estar Disponible en la sucursal donde se devolvio
    id_disponible = _id_por_nombre(cursor, "Estados_Vehiculo", "id_Estado", "nombre_Estado", "Disponible")
    cursor.execute(
        """
        UPDATE Vehiculos
        SET id_Estado = %s, id_Sucursal_Actual = %s, kilometraje_Actual = COALESCE(%s, kilometraje_Actual)
        WHERE id_Vehiculo = %s
        """,
        (id_disponible, contrato["id_Sucursal_Devolucion_Prevista"], km_llegada, contrato["id_Vehiculo"]),
    )