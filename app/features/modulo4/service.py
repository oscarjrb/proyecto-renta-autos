from decimal import Decimal
from app.core.database import fetch_all, fetch_one, get_connection
from app.core.dinero import TASA_ISV, redondear_dinero
from .schemas import ErrorCotizacion, parsear_fechas

# Consulta base de contratos, la usan el listado, mis contratos y la edicion
SQL_CONTRATOS_BASE = """
    SELECT
        ct.id_Contrato,
        ct.id_Cliente,
        ct.id_Estado_Contrato,
        ct.id_Sucursal_Devolucion_Prevista,
        ct.fecha_Inicio,
        ct.fecha_Fin_Estimada,
        ct.fecha_Creacion_Contrato,
        ct.monto_Subtotal,
        ct.deposito_garantia,
        ec.nombre_Estado_Contrato AS estado,
        CONCAT_WS(' ', cl.primer_Nombre, cl.segundo_Nombre,
                  cl.primer_Apellido, cl.segundo_Apellido) AS cliente,
        cl.rtn,
        v.placa,
        CONCAT_WS(' ', ma.nombre_Marca, mo.nombre_Modelo, ve.nombre_Version) AS vehiculo
    FROM Contratos ct
    JOIN Estados_Contrato ec ON ec.id_Estado_Contrato = ct.id_Estado_Contrato
    JOIN Clientes cl ON cl.id_Cliente = ct.id_Cliente
    JOIN Vehiculos v ON v.id_Vehiculo = ct.id_Vehiculo
    JOIN Versiones ve ON ve.id_Version = v.id_Version
    JOIN Modelos mo ON mo.id_Modelo = ve.id_Modelo
    JOIN Marcas ma ON ma.id_Marca = mo.id_Marca
"""


def calcular_dias_renta(inicio, fin):
    # Se cobra por dia, cualquier fraccion de dia cuenta como un dia completo
    segundos = (fin - inicio).total_seconds()
    dias = int(segundos // 86400)
    if segundos % 86400 > 0:
        dias += 1
    return max(1, dias)


def obtener_cliente(cursor, rtn=None, id_cliente=None):
    sql = """
        SELECT
            c.id_Cliente,
            c.rtn,
            c.es_Exonerado,
            CONCAT_WS(' ', c.primer_Nombre, c.segundo_Nombre,
                      c.primer_Apellido, c.segundo_Apellido) AS nombre,
            (SELECT MAX(l.fecha_Vencimiento) FROM Licencias l WHERE l.id_Cliente = c.id_Cliente) AS licencia_vence,
            (SELECT t.id_Tarjeta FROM Tarjetas_Cliente t WHERE t.id_Cliente = c.id_Cliente ORDER BY t.es_Principal DESC, t.id_Tarjeta LIMIT 1) AS id_tarjeta,
            (SELECT t.ultimos_Digitos FROM Tarjetas_Cliente t WHERE t.id_Cliente = c.id_Cliente ORDER BY t.es_Principal DESC, t.id_Tarjeta LIMIT 1) AS ultimos_digitos
        FROM Clientes c
    """
    if rtn is not None:
        cursor.execute(sql + " WHERE c.rtn = %s", (rtn,))
    else:
        cursor.execute(sql + " WHERE c.id_Cliente = %s", (id_cliente,))
    return cursor.fetchone()


def obtener_cliente_por_usuario(id_usuario):
    return fetch_one(
        """
        SELECT c.id_Cliente, c.rtn, c.es_Exonerado,
               CONCAT_WS(' ', c.primer_Nombre, c.segundo_Nombre, c.primer_Apellido, c.segundo_Apellido) AS nombre
        FROM Clientes c
        WHERE c.id_Usuario = %s
        """,
        (id_usuario,),
    )


def obtener_vehiculos_disponibles(cursor, inicio, fin, id_vehiculo=None, categoria=None):
    sql = """
        SELECT
            v.id_Vehiculo, v.placa, v.color, v.kilometraje_Actual,
            v.id_Sucursal_Actual, s.nombre_Sucursal,
            ma.nombre_Marca, mo.nombre_Modelo, ve.nombre_Version, ve.anio, ve.capacidad_Pasajeros,
            cv.nombre_Categoria_Vehiculo AS categoria_vehiculo,
            tr.nombre_Transmision, cp.nombre_Gama, cp.monto_garantia,
            COALESCE(v.tarifa_Personalizada, ve.tarifa_Diaria) AS tarifa_dia
        FROM Vehiculos v
        JOIN Versiones ve ON ve.id_Version = v.id_Version
        JOIN Categorias_Vehiculo cv ON cv.id_Categoria_Vehiculo = ve.id_Categoria_Vehiculo
        JOIN Modelos mo ON mo.id_Modelo = ve.id_Modelo
        JOIN Marcas ma ON ma.id_Marca = mo.id_Marca
        JOIN Categorias_Presupuesto cp ON cp.id_Categoria_Presupuesto = ve.id_Categoria_Presupuesto
        JOIN Tipos_Transmision tr ON tr.id_Transmision = ve.id_Transmision
        JOIN Sucursales s ON s.id_Sucursal = v.id_Sucursal_Actual
        JOIN Estados_Vehiculo ev ON ev.id_Estado = v.id_Estado
        WHERE ev.nombre_Estado IN ('Disponible', 'Alquilado')
          -- que no tenga otro contrato que se cruce con esas fechas
          AND NOT EXISTS (
              SELECT 1
              FROM Contratos c
              JOIN Estados_Contrato ec ON ec.id_Estado_Contrato = c.id_Estado_Contrato
              WHERE c.id_Vehiculo = v.id_Vehiculo
                AND ec.nombre_Estado_Contrato IN ('Borrador', 'Activo')
                AND c.fecha_Inicio < %s
                AND c.fecha_Fin_Estimada > %s
          )
    """
    parametros = [fin, inicio]
    if id_vehiculo is not None:
        sql += " AND v.id_Vehiculo = %s"
        parametros.append(id_vehiculo)
    if categoria:
        sql += " AND cv.nombre_Categoria_Vehiculo = %s"
        parametros.append(categoria.strip())

    sql += " ORDER BY ma.nombre_Marca, mo.nombre_Modelo, tarifa_dia"
    cursor.execute(sql, parametros)
    return cursor.fetchall()


def validar_licencia_cliente(cliente, fecha_devolucion):
    vence = cliente["licencia_vence"]
    if vence is None:
        raise ErrorCotizacion("El cliente no tiene licencia de conducir registrada.")
    if vence < fecha_devolucion.date():
        raise ErrorCotizacion(
            f"La licencia vence el {vence:%d/%m/%Y}, antes de la devolucion ({fecha_devolucion:%d/%m/%Y})."
        )


def calcular_totales(tarifa_dia, dias, exonerado, deposito):
    subtotal = redondear_dinero(Decimal(str(tarifa_dia)) * dias)
    isv = Decimal("0.00") if exonerado else redondear_dinero(subtotal * TASA_ISV)
    return {
        "subtotal": subtotal,
        "isv": isv,
        "total": redondear_dinero(subtotal + isv),
        "deposito": redondear_dinero(deposito),
        "exonerado": bool(exonerado),
    }


def armar_cotizacion(cursor, solicitud):
    cliente = obtener_cliente(cursor, id_cliente=solicitud.id_cliente)
    if cliente is None:
        raise ErrorCotizacion("El cliente seleccionado no existe.")
    validar_licencia_cliente(cliente, solicitud.fin)

    vehiculos = obtener_vehiculos_disponibles(cursor, solicitud.inicio, solicitud.fin, solicitud.id_vehiculo)
    if not vehiculos:
        raise ErrorCotizacion("El vehiculo ya no esta disponible para esas fechas.")
    vehiculo = vehiculos[0]

    cursor.execute("SELECT nombre_Sucursal FROM Sucursales WHERE id_Sucursal = %s", (solicitud.id_sucursal_devolucion,))
    sucursal = cursor.fetchone()
    if sucursal is None:
        raise ErrorCotizacion("La sucursal de devolucion no existe.")

    dias = calcular_dias_renta(solicitud.inicio, solicitud.fin)
    totales = calcular_totales(vehiculo["tarifa_dia"], dias, cliente["es_Exonerado"], vehiculo["monto_garantia"])
    return {
        "cliente": cliente,
        "vehiculo": vehiculo,
        "sucursal_devolucion": sucursal["nombre_Sucursal"],
        "dias": dias,
        "totales": totales,
    }


def datos_formulario():
    return {
        "sucursales": fetch_all("SELECT id_Sucursal, nombre_Sucursal FROM Sucursales ORDER BY nombre_Sucursal"),
        "categorias": fetch_all(
            "SELECT id_Categoria_Vehiculo, nombre_Categoria_Vehiculo FROM Categorias_Vehiculo ORDER BY nombre_Categoria_Vehiculo"
        ),
    }


def buscar_cliente_por_rtn(rtn):
    conexion = get_connection()
    try:
        with conexion.cursor() as cursor:
            cliente = obtener_cliente(cursor, rtn=rtn)
    finally:
        conexion.close()

    if cliente is None:
        return None
    vence = cliente["licencia_vence"]
    return {
        "id": cliente["id_Cliente"],
        "nombre": cliente["nombre"],
        "rtn": cliente["rtn"],
        "exonerado": bool(cliente["es_Exonerado"]),
        "licencia_vence": vence.isoformat() if vence else None,
        "tarjeta": cliente["ultimos_digitos"],
    }


def listar_vehiculos(inicio_txt, fin_txt, categoria=None):
    inicio, fin = parsear_fechas(inicio_txt, fin_txt)
    conexion = get_connection()
    try:
        with conexion.cursor() as cursor:
            filas = obtener_vehiculos_disponibles(cursor, inicio, fin, categoria=categoria)
    finally:
        conexion.close()

    lista = [
        {
            "id": fila["id_Vehiculo"],
            "descripcion": f"{fila['nombre_Marca']} {fila['nombre_Modelo']} {fila['nombre_Version']} {fila['anio']}",
            "categoria": fila["categoria_vehiculo"],
            "placa": fila["placa"],
            "color": fila["color"],
            "transmision": fila["nombre_Transmision"],
            "pasajeros": fila["capacidad_Pasajeros"],
            "gama": fila["nombre_Gama"],
            "sucursal": fila["nombre_Sucursal"],
            "tarifa_dia": float(fila["tarifa_dia"]),
            "deposito": float(fila["monto_garantia"]),
        }
        for fila in filas
    ]
    return {"dias": calcular_dias_renta(inicio, fin), "vehiculos": lista}


def cotizar(solicitud):
    conexion = get_connection()
    try:
        with conexion.cursor() as cursor:
            return armar_cotizacion(cursor, solicitud)
    finally:
        conexion.close()


def abrir_contrato(solicitud, id_usuario):
    conexion = get_connection()
    try:
        conexion.begin()
        with conexion.cursor() as cursor:
            # Se bloquea el vehiculo hasta terminar, para que dos personas no lo reserven al mismo tiempo
            cursor.execute("SELECT id_Vehiculo, id_Sucursal_Actual FROM Vehiculos WHERE id_Vehiculo = %s FOR UPDATE", (solicitud.id_vehiculo,))
            vehiculo_bloqueado = cursor.fetchone()
            if vehiculo_bloqueado is None:
                raise ErrorCotizacion("El vehiculo seleccionado no existe.")

            cursor.execute("SELECT id_Empleado FROM Empleados WHERE id_Usuario = %s", (id_usuario,))
            empleado = cursor.fetchone()
            if empleado is None:
                cursor.execute("SELECT id_Cliente FROM Clientes WHERE id_Usuario = %s", (id_usuario,))
                cliente_usr = cursor.fetchone()
                if cliente_usr is None:
                    raise ErrorCotizacion("Tu usuario no tiene perfil de empleado ni de cliente registrado.")
                solicitud.id_cliente = cliente_usr["id_Cliente"]
                cursor.execute(
                    """
                    SELECT e.id_Empleado
                    FROM Empleados e
                    JOIN Tipos_Empleado te ON te.id_Tipo_Empleado = e.id_Tipo_Empleado
                    WHERE te.nombre_Tipo_Empleado = 'Asesor de Alquiler' AND e.id_Sucursal = %s
                    LIMIT 1
                    """,
                    (vehiculo_bloqueado["id_Sucursal_Actual"],),
                )
                empleado = cursor.fetchone()
                if empleado is None:
                    raise ErrorCotizacion("No hay un asesor asignado a la sucursal del vehiculo.")

            cot = armar_cotizacion(cursor, solicitud)
            cursor.execute("SELECT id_Estado_Contrato FROM Estados_Contrato WHERE nombre_Estado_Contrato = %s", ("Borrador",))
            estado = cursor.fetchone()
            if estado is None:
                raise ErrorCotizacion("No existe el estado de contrato 'Borrador' en la BD.")

            vehiculo = cot["vehiculo"]
            totales = cot["totales"]
            cursor.execute(
                """
                INSERT INTO Contratos (
                    id_Empleado, id_Cliente, id_Tarjeta, id_Vehiculo,
                    id_Sucursal_Salida, id_Sucursal_Devolucion_Prevista,
                    fecha_Inicio, fecha_Fin_Estimada, kilometraje_Salida,
                    monto_Subtotal, deposito_garantia, id_Estado_Contrato
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    empleado["id_Empleado"], solicitud.id_cliente, cot["cliente"]["id_tarjeta"],
                    solicitud.id_vehiculo, vehiculo["id_Sucursal_Actual"], solicitud.id_sucursal_devolucion,
                    solicitud.inicio, solicitud.fin, vehiculo["kilometraje_Actual"],
                    totales["subtotal"], totales["deposito"], estado["id_Estado_Contrato"],
                ),
            )
            id_contrato = cursor.lastrowid
        conexion.commit()
        return id_contrato
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()


def obtener_contrato(id_contrato):
    return fetch_one(f"{SQL_CONTRATOS_BASE} WHERE ct.id_Contrato = %s", (id_contrato,))


def obtener_contrato_edicion(id_contrato):
    contrato = obtener_contrato(id_contrato)
    if contrato is None:
        return None
    return {
        "contrato": contrato,
        "estados": fetch_all("SELECT id_Estado_Contrato, nombre_Estado_Contrato FROM Estados_Contrato ORDER BY id_Estado_Contrato"),
        "sucursales": fetch_all("SELECT id_Sucursal, nombre_Sucursal FROM Sucursales ORDER BY nombre_Sucursal"),
    }


def actualizar_contrato_admin(id_contrato, id_estado_contrato, id_sucursal_devolucion):
    conexion = get_connection()
    try:
        conexion.begin()
        with conexion.cursor() as cursor:
            cursor.execute(
                """
                SELECT ct.id_Contrato, ec.nombre_Estado_Contrato AS estado_actual
                FROM Contratos ct
                JOIN Estados_Contrato ec ON ec.id_Estado_Contrato = ct.id_Estado_Contrato
                WHERE ct.id_Contrato = %s
                FOR UPDATE
                """,
                (id_contrato,),
            )
            contrato = cursor.fetchone()
            if contrato is None:
                raise ErrorCotizacion("El contrato indicado no existe")
            if contrato["estado_actual"] == "Finalizado":
                raise ErrorCotizacion("Este contrato ya está Finalizado y no puede modificarse")

            cursor.execute(
                "UPDATE Contratos SET id_Estado_Contrato = %s, id_Sucursal_Devolucion_Prevista = %s WHERE id_Contrato = %s",
                (id_estado_contrato, id_sucursal_devolucion, id_contrato),
            )
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()


def listar_cotizaciones(estado=None, rtn=None, id_cliente=None):
    sql = f"{SQL_CONTRATOS_BASE} WHERE 1=1"
    parametros = []
    if id_cliente:
        sql += " AND ct.id_Cliente = %s"
        parametros.append(id_cliente)
    if estado:
        sql += " AND ec.nombre_Estado_Contrato = %s"
        parametros.append(estado)
    if rtn:
        sql += " AND cl.rtn LIKE %s"
        parametros.append(f"%{rtn}%")
    sql += " ORDER BY ct.id_Contrato DESC"
    return fetch_all(sql, parametros)


def eliminar_cotizacion_borrador(id_contrato):
    conexion = get_connection()
    try:
        conexion.begin()
        with conexion.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    ct.id_Contrato,
                    ec.nombre_Estado_Contrato AS estado,
                    (SELECT COUNT(*) FROM Facturas f WHERE f.id_Contrato = ct.id_Contrato) AS num_facturas,
                    (SELECT COUNT(*) FROM Inspecciones i WHERE i.id_Contrato = ct.id_Contrato) AS num_inspecciones
                FROM Contratos ct
                JOIN Estados_Contrato ec ON ec.id_Estado_Contrato = ct.id_Estado_Contrato
                WHERE ct.id_Contrato = %s
                FOR UPDATE
                """,
                (id_contrato,),
            )
            contrato = cursor.fetchone()
            if contrato is None:
                raise ErrorCotizacion("La cotizacion/contrato no existe.")
            if contrato["estado"] != "Borrador":
                raise ErrorCotizacion(f"Solo se pueden eliminar cotizaciones en estado 'Borrador' (estado actual: {contrato['estado']}).")
            if contrato["num_facturas"] > 0 or contrato["num_inspecciones"] > 0:
                raise ErrorCotizacion("No se puede eliminar porque ya tiene facturas o inspecciones asociadas.")

            cursor.execute("SELECT id_Estado_Contrato FROM Estados_Contrato WHERE nombre_Estado_Contrato = %s", ("Cancelado",))
            estado_cancelado = cursor.fetchone()
            if estado_cancelado is None:
                raise ErrorCotizacion("No existe el estado 'Cancelado' en la BD.")

            cursor.execute("UPDATE Contratos SET id_Estado_Contrato = %s WHERE id_Contrato = %s", (estado_cancelado["id_Estado_Contrato"], id_contrato))
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()