from pymysql.cursors import DictCursor
from pymysql.err import IntegrityError
from app.core.database import get_connection
from .schemas import CrearInspeccion, ActualizarInspeccion


def _cursor_diccionario(conexion):
    return conexion.cursor(DictCursor)


def _obtener_columnas_tabla(cursor, tabla: str) -> set[str]:
    cursor.execute(f"SHOW COLUMNS FROM {tabla}")
    return {fila["Field"].lower() for fila in cursor.fetchall()}


def _normalizar_silueta(tipo_carroceria: str | None) -> str:
    texto = str(tipo_carroceria or "").strip().lower()
    if "pick" in texto:
        return "pickup"
    if "suv" in texto or "camioneta" in texto:
        return "suv"
    return "sedan"


def listar_inspecciones():
    """Devuelve todas las inspecciones con nombres legibles de empleado y tipo"""
    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            consulta = """
                SELECT
                    i.id_Inspeccion,
                    i.id_Contrato,
                    i.id_Empleado,
                    CONCAT(e.primer_Nombre, ' ', e.primer_Apellido) AS nombre_Empleado,
                    i.id_Tipo_Inspeccion,
                    ti.nombre_Tipo_Inspeccion,
                    i.kilometraje,
                    i.nivel_Combustible,
                    i.observaciones,
                    i.marcas_danos,
                    i.fecha_Hora_Inspeccion
                FROM Inspecciones i
                INNER JOIN Empleados e ON i.id_Empleado = e.id_Empleado
                INNER JOIN Tipos_Inspeccion ti ON i.id_Tipo_Inspeccion = ti.id_Tipo_Inspeccion
                ORDER BY i.id_Inspeccion DESC
            """
            cursor.execute(consulta)
            return cursor.fetchall()
    finally:
        conexion.close()


def obtener_inspeccion_por_id(id_inspeccion: int):
    """Busca una inspección por su ID para cargarla al editar o validar si existe"""
    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            cursor.execute(
                "SELECT * FROM Inspecciones WHERE id_Inspeccion = %s",
                (id_inspeccion,),
            )
            return cursor.fetchone()
    finally:
        conexion.close()


def obtener_empleado_sesion(id_empleado=None, id_usuario=None, correo=None):
    """Obtiene los datos del empleado asociado a la sesión actual"""
    if not id_empleado and not id_usuario and not correo:
        return None

    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            columnas = _obtener_columnas_tabla(cursor, "Empleados")
            if id_empleado:
                cursor.execute(
                    """
                    SELECT
                        id_Empleado,
                        CONCAT(primer_Nombre, ' ', primer_Apellido) AS nombre,
                        correo
                    FROM Empleados
                    WHERE id_Empleado = %s
                    LIMIT 1
                    """,
                    (id_empleado,),
                )
                fila = cursor.fetchone()
                if fila:
                    return fila

            if id_usuario and "id_usuario" in columnas:
                cursor.execute(
                    """
                    SELECT
                        id_Empleado,
                        CONCAT(primer_Nombre, ' ', primer_Apellido) AS nombre,
                        correo
                    FROM Empleados
                    WHERE id_usuario = %s
                    LIMIT 1
                    """,
                    (id_usuario,),
                )
                fila = cursor.fetchone()
                if fila:
                    return fila

            if correo and "correo" in columnas:
                cursor.execute(
                    """
                    SELECT
                        id_Empleado,
                        CONCAT(primer_Nombre, ' ', primer_Apellido) AS nombre,
                        correo
                    FROM Empleados
                    WHERE LOWER(correo) = LOWER(%s)
                    LIMIT 1
                    """,
                    (correo,),
                )
                return cursor.fetchone()

            return None
    finally:
        conexion.close()


def listar_contratos():
    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            consulta = """
                SELECT
                    c.id_Contrato,
                    c.id_Vehiculo,
                    c.kilometraje_Salida,
                    m.nombre_Modelo,
                    m.tipo_Carroceria
                FROM Contratos c
                INNER JOIN Vehiculos v ON c.id_Vehiculo = v.id_Vehiculo
                INNER JOIN Versiones ver ON v.id_Version = ver.id_Version
                INNER JOIN Modelos m ON ver.id_Modelo = m.id_Modelo
                ORDER BY c.id_Contrato DESC
            """
            cursor.execute(consulta)
            filas = cursor.fetchall()
            for fila in filas:
                fila["clave_silueta"] = _normalizar_silueta(fila.get("tipo_Carroceria"))
            return filas
    finally:
        conexion.close()


def listar_tipos_inspeccion():
    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            cursor.execute(
                "SELECT id_Tipo_Inspeccion, nombre_Tipo_Inspeccion FROM Tipos_Inspeccion ORDER BY id_Tipo_Inspeccion ASC"
            )
            return cursor.fetchall()
    finally:
        conexion.close()


def listar_empleados(solo_inspectores: bool = False):
    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            columnas = _obtener_columnas_tabla(cursor, "Empleados")
            condicion = ""
            params = ()

            if solo_inspectores:
                if "correo" in columnas:
                    condicion = "WHERE LOWER(correo) LIKE %s"
                    params = ("inspector%",)
                elif "rol" in columnas:
                    condicion = "WHERE LOWER(rol) LIKE %s"
                    params = ("%inspect%",)
                elif "cargo" in columnas:
                    condicion = "WHERE LOWER(cargo) LIKE %s"
                    params = ("%inspect%",)
                elif "puesto" in columnas:
                    condicion = "WHERE LOWER(puesto) LIKE %s"
                    params = ("%inspect%",)

            consulta = f"""
                SELECT
                    id_Empleado,
                    CONCAT(primer_Nombre, ' ', primer_Apellido) AS nombre
                FROM Empleados
                {condicion}
                ORDER BY nombre ASC
            """
            cursor.execute(consulta, params)
            return cursor.fetchall()
    finally:
        conexion.close()


def listar_catalogos_inspeccion(solo_inspectores: bool = True):
    return {
        "tipos_inspeccion": listar_tipos_inspeccion(),
        "contratos": listar_contratos(),
        "empleados": listar_empleados(solo_inspectores=solo_inspectores),
    }


def crear_inspeccion(datos: CrearInspeccion):
    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            cursor.execute(
                "SELECT id_Contrato FROM Contratos WHERE id_Contrato = %s",
                (datos.id_Contrato,),
            )
            if not cursor.fetchone():
                raise ValueError("El contrato especificado no existe.")

            cursor.execute(
                "SELECT id_Empleado FROM Empleados WHERE id_Empleado = %s",
                (datos.id_Empleado,),
            )
            if not cursor.fetchone():
                raise ValueError("El empleado inspector especificado no existe.")

            cursor.execute(
                "SELECT id_Tipo_Inspeccion FROM Tipos_Inspeccion WHERE id_Tipo_Inspeccion = %s",
                (datos.id_Tipo_Inspeccion,),
            )
            if not cursor.fetchone():
                raise ValueError("El tipo de inspección especificado no existe.")

            marcas_a_guardar = datos.marcas_danos if datos.marcas_danos else "[]"

            consulta = """
                INSERT INTO Inspecciones (
                    id_Contrato,
                    id_Empleado,
                    id_Tipo_Inspeccion,
                    kilometraje,
                    nivel_Combustible,
                    observaciones,
                    marcas_danos
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(
                consulta,
                (
                    datos.id_Contrato,
                    datos.id_Empleado,
                    datos.id_Tipo_Inspeccion,
                    datos.kilometraje,
                    datos.nivel_Combustible,
                    datos.observaciones,
                    marcas_a_guardar,
                ),
            )
            nuevo_id = cursor.lastrowid
        conexion.commit()
        return obtener_inspeccion_por_id(nuevo_id)
    except IntegrityError as error:
        conexion.rollback()
        if error.args and error.args[0] == 1062:
            raise ValueError("Ya existe una inspección de ese tipo registrada para este contrato.")
        raise ValueError(f"Error de integridad en base de datos: {error}")
    finally:
        conexion.close()


def actualizar_inspeccion(id_inspeccion: int, datos: ActualizarInspeccion):
    actual = obtener_inspeccion_por_id(id_inspeccion)
    if not actual:
        raise ValueError("La inspección que intentas editar no existe.")

    nuevo_tipo = (
        datos.id_Tipo_Inspeccion
        if datos.id_Tipo_Inspeccion is not None
        else actual["id_Tipo_Inspeccion"]
    )
    nuevo_kilometraje = (
        datos.kilometraje
        if datos.kilometraje is not None
        else actual["kilometraje"]
    )
    nuevo_combustible = (
        datos.nivel_Combustible
        if datos.nivel_Combustible is not None
        else actual["nivel_Combustible"]
    )
    nuevas_observaciones = (
        datos.observaciones
        if datos.observaciones is not None
        else actual["observaciones"]
    )
    nuevas_marcas = (
        datos.marcas_danos
        if datos.marcas_danos is not None
        else (actual.get("marcas_danos") or "[]")
    )

    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            consulta = """
                UPDATE Inspecciones
                SET id_Tipo_Inspeccion = %s,
                    kilometraje = %s,
                    nivel_Combustible = %s,
                    observaciones = %s,
                    marcas_danos = %s
                WHERE id_Inspeccion = %s
            """
            cursor.execute(
                consulta,
                (
                    nuevo_tipo,
                    nuevo_kilometraje,
                    nuevo_combustible,
                    nuevas_observaciones,
                    nuevas_marcas,
                    id_inspeccion,
                ),
            )
        conexion.commit()
        return obtener_inspeccion_por_id(id_inspeccion)
    except IntegrityError as error:
        conexion.rollback()
        if error.args and error.args[0] == 1062:
            raise ValueError("Ya existe una inspección de ese tipo registrada para este contrato.")
        raise ValueError("No se pudo actualizar: revisa los datos ingresados.")
    finally:
        conexion.close()


def eliminar_inspeccion(id_inspeccion: int):
    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            cursor.execute(
                "DELETE FROM Inspecciones WHERE id_Inspeccion = %s",
                (id_inspeccion,),
            )
            eliminados = cursor.rowcount
        conexion.commit()
        return eliminados > 0
    finally:
        conexion.close()