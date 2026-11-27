"""Modulo 4 - Consultas SQL y calculos de cotizacion/contrato"""

from decimal import ROUND_HALF_UP, Decimal
from app.core.database import get_connection
from .schemas import ErrorCotizacion, parsear_fechas

TASA_ISV = Decimal("0.15")
CENTAVO = Decimal("0.01")

def redondear_dinero(valor):
    # Redondea a 2
    return Decimal(str(valor)).quantize(CENTAVO, rounding=ROUND_HALF_UP)

def calcular_dias_renta(inicio, fin):
    # Bloques de 24 horas, si sobran horas, cuenta como otro dia (minimo 1)
    segundos = (fin - inicio).total_seconds()
    if segundos <= 0:
        return 1

    dias = int(segundos // 86400)
    if segundos % 86400 > 0:
        dias = dias + 1

    if dias < 1:
        return 1
    return dias

def obtener_cliente(cursor, rtn=None, id_cliente=None):
    sql = """
        SELECT
            c.id_Cliente,
            c.rtn,
            c.es_Exonerado,
            CONCAT_WS(' ', c.primer_Nombre, c.segundo_Nombre,
                      c.primer_Apellido, c.segundo_Apellido) AS nombre,
            (SELECT MAX(l.fecha_Vencimiento)
               FROM Licencias l
              WHERE l.id_Cliente = c.id_Cliente) AS licencia_vence,
            (SELECT t.id_Tarjeta
               FROM Tarjetas_Cliente t
              WHERE t.id_Cliente = c.id_Cliente
              ORDER BY t.es_Principal DESC, t.id_Tarjeta
              LIMIT 1) AS id_tarjeta,
            (SELECT t.ultimos_Digitos
               FROM Tarjetas_Cliente t
              WHERE t.id_Cliente = c.id_Cliente
              ORDER BY t.es_Principal DESC, t.id_Tarjeta
              LIMIT 1) AS ultimos_digitos
        FROM Clientes c
    """
    if rtn is not None:
        cursor.execute(sql + " WHERE c.rtn = %s", (rtn,))
    else:
        cursor.execute(sql + " WHERE c.id_Cliente = %s", (id_cliente,))
    return cursor.fetchone()

def obtener_vehiculos_disponibles(cursor, inicio, fin, id_vehiculo=None):
    # Un vehiculo esta libre si su estado lo permite y NO tiene un contrato
    # Reservado o Activo cuyas fechas se crucen con [inicio, fin]
    sql = """
        SELECT
            v.id_Vehiculo,
            v.placa,
            v.color,
            v.kilometraje_Actual,
            v.id_Sucursal_Actual,
            s.nombre_Sucursal,
            ma.nombre_Marca,
            mo.nombre_Modelo,
            ve.nombre_Version,
            ve.anio,
            ve.capacidad_Pasajeros,
            tr.nombre_Transmision,
            cp.nombre_Gama,
            cp.monto_garantia,
            COALESCE(v.tarifa_Personalizada, ve.tarifa_Diaria) AS tarifa_dia
        FROM Vehiculos v
        JOIN Versiones ve ON ve.id_Version = v.id_Version
        JOIN Modelos mo ON mo.id_Modelo = ve.id_Modelo
        JOIN Marcas ma ON ma.id_Marca = mo.id_Marca
        JOIN Categorias_Presupuesto cp ON cp.id_Categoria_Presupuesto = ve.id_Categoria_Presupuesto
        JOIN Tipos_Transmision tr ON tr.id_Transmision = ve.id_Transmision
        JOIN Sucursales s ON s.id_Sucursal = v.id_Sucursal_Actual
        JOIN Estados_Vehiculo ev ON ev.id_Estado = v.id_Estado
        WHERE ev.nombre_Estado IN ('Disponible', 'En Renta')
          AND NOT EXISTS (
              SELECT 1
                FROM Contratos c
                JOIN Estados_Contrato ec ON ec.id_Estado_Contrato = c.id_Estado_Contrato
               WHERE c.id_Vehiculo = v.id_Vehiculo
                 AND ec.nombre_Estado_Contrato IN ('Reservado', 'Activo')
                 AND c.fecha_Inicio < %s
                 AND c.fecha_Fin_Estimada > %s
          )
    """
    parametros = [fin, inicio]
    if id_vehiculo is not None:
        sql = sql + " AND v.id_Vehiculo = %s"
        parametros.append(id_vehiculo)

    sql = sql + " ORDER BY ma.nombre_Marca, mo.nombre_Modelo, tarifa_dia"
    cursor.execute(sql, parametros)
    return cursor.fetchall()

def validar_licencia_cliente(cliente, fecha_devolucion):
    vence = cliente["licencia_vence"]
    if vence is None:
        raise ErrorCotizacion("El cliente no tiene licencia de conducir registrada.")
    if vence < fecha_devolucion.date():
        raise ErrorCotizacion(
            f"La licencia vence el {vence:%d/%m/%Y}, antes de la devolución ({fecha_devolucion:%d/%m/%Y})."
        )

def calcular_totales(tarifa_dia, dias, exonerado, deposito):
    subtotal = redondear_dinero(Decimal(str(tarifa_dia)) * dias)

    if exonerado:
        isv = Decimal("0.00")
    else:
        isv = redondear_dinero(subtotal * TASA_ISV)

    total = redondear_dinero(subtotal + isv)

    return {
        "alquiler": subtotal,
        "subtotal": subtotal,
        "isv": isv,
        "total": total,
        "deposito": redondear_dinero(deposito),
        "exonerado": bool(exonerado),
    }

def armar_cotizacion(cursor, solicitud):
    cliente = obtener_cliente(cursor, id_cliente=solicitud.id_cliente)
    if cliente is None:
        raise ErrorCotizacion("El cliente seleccionado no existe.")

    validar_licencia_cliente(cliente, solicitud.fin)

    vehiculos = obtener_vehiculos_disponibles(
        cursor, solicitud.inicio, solicitud.fin, solicitud.id_vehiculo
    )
    if not vehiculos:
        raise ErrorCotizacion("El vehiculo ya no esta disponible para esas fechas.")
    vehiculo = vehiculos[0]

    cursor.execute(
        "SELECT nombre_Sucursal FROM Sucursales WHERE id_Sucursal = %s",
        (solicitud.id_sucursal_devolucion,),
    )
    sucursal = cursor.fetchone()
    if sucursal is None:
        raise ErrorCotizacion("La sucursal de devolucion no existe.")

    dias = calcular_dias_renta(solicitud.inicio, solicitud.fin)
    totales = calcular_totales(
        vehiculo["tarifa_dia"],
        dias,
        cliente["es_Exonerado"],
        vehiculo["monto_garantia"],
    )

    return {
        "cliente": cliente,
        "vehiculo": vehiculo,
        "sucursal_devolucion": sucursal["nombre_Sucursal"],
        "dias": dias,
        "totales": totales,
    }

# --- Funciones que llama router.py ---
def datos_formulario():
    conexion = get_connection()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id_Sucursal, nombre_Sucursal FROM Sucursales ORDER BY nombre_Sucursal"
            )
            sucursales = cursor.fetchall()
        return sucursales
    finally:
        conexion.close()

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

def listar_vehiculos(inicio_txt, fin_txt):
    inicio, fin = parsear_fechas(inicio_txt, fin_txt)
    conexion = get_connection()
    try:
        with conexion.cursor() as cursor:
            filas = obtener_vehiculos_disponibles(cursor, inicio, fin)
    finally:
        conexion.close()

    lista = []
    for fila in filas:
        descripcion = (
            f"{fila['nombre_Marca']} {fila['nombre_Modelo']} "
            f"{fila['nombre_Version']} {fila['anio']}"
        )
        lista.append({
            "id": fila["id_Vehiculo"],
            "descripcion": descripcion,
            "placa": fila["placa"],
            "color": fila["color"],
            "transmision": fila["nombre_Transmision"],
            "pasajeros": fila["capacidad_Pasajeros"],
            "gama": fila["nombre_Gama"],
            "sucursal": fila["nombre_Sucursal"],
            "tarifa_dia": float(fila["tarifa_dia"]),
            "deposito": float(fila["monto_garantia"]),
        })

    return {
        "dias": calcular_dias_renta(inicio, fin),
        "vehiculos": lista,
    }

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
            # 1.- Verificar que el usuario tenga un empleado asociado
            cursor.execute(
                "SELECT id_Empleado FROM Empleados WHERE id_Usuario = %s",
                (id_usuario,),
            )
            empleado = cursor.fetchone()
            if empleado is None:
                raise ErrorCotizacion(
                    "Tu usuario no está registrado como empleado, así que no puede abrir contratos."
                )

            # 2.- Bloquear la fila del vehiculo mientras dura esta transaccion
            cursor.execute(
                "SELECT id_Vehiculo FROM Vehiculos WHERE id_Vehiculo = %s FOR UPDATE",
                (solicitud.id_vehiculo,),
            )

            # 3.- Volver a calcular la cotizacion
            cot = armar_cotizacion(cursor, solicitud)

            # 4.- Buscar el estado inicial 'Borrador'
            cursor.execute(
                "SELECT id_Estado_Contrato FROM Estados_Contrato WHERE nombre_Estado_Contrato = %s",
                ("Borrador",),
            )
            estado = cursor.fetchone()
            if estado is None:
                raise ErrorCotizacion("No existe el estado de contrato 'Borrador' en la BD.")

            vehiculo = cot["vehiculo"]
            totales = cot["totales"]

            # 5.- Guardar el contrato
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
                    empleado["id_Empleado"],
                    solicitud.id_cliente,
                    cot["cliente"]["id_tarjeta"],
                    solicitud.id_vehiculo,
                    vehiculo["id_Sucursal_Actual"],
                    solicitud.id_sucursal_devolucion,
                    solicitud.inicio,
                    solicitud.fin,
                    vehiculo["kilometraje_Actual"],
                    totales["subtotal"],
                    totales["deposito"],
                    estado["id_Estado_Contrato"],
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
                    ec.nombre_Estado_Contrato AS estado,
                    CONCAT_WS(' ', cl.primer_Nombre, cl.primer_Apellido) AS cliente,
                    cl.rtn,
                    v.placa,
                    CONCAT_WS(' ', ma.nombre_Marca, mo.nombre_Modelo) AS vehiculo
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
    finally:
        conexion.close()