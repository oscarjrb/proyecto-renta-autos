from pymysql.err import IntegrityError
from app.core.database import get_connection
from .schemas import InspeccionCreate, InspeccionUpdate


def listar_inspecciones():
    """Devuelve todas las inspecciones con nombres legibles de empleado y tipo."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql = """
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
                    i.fecha_Hora_Inspeccion
                FROM Inspecciones i
                INNER JOIN Empleados e ON i.id_Empleado = e.id_Empleado
                INNER JOIN Tipos_Inspeccion ti ON i.id_Tipo_Inspeccion = ti.id_Tipo_Inspeccion
                ORDER BY i.id_Inspeccion DESC
            """
            cursor.execute(sql)
            return cursor.fetchall()
    finally:
        conn.close()


def obtener_inspeccion_por_id(id_inspeccion: int):
    """Busca una inspección por su ID para cargarla al editar o validar existencia."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM Inspecciones WHERE id_Inspeccion = %s",
                (id_inspeccion,),
            )
            return cursor.fetchone()
    finally:
        conn.close()


def listar_contratos():
    """Lista los contratos disponibles para el <select> del formulario."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id_Contrato, id_Vehiculo, kilometraje_Salida FROM Contratos ORDER BY id_Contrato DESC"
            )
            return cursor.fetchall()
    finally:
        conn.close()


def listar_tipos_inspeccion():
    """Lista los tipos de inspección (Entrada / Salida) para el <select>."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id_Tipo_Inspeccion, nombre_Tipo_Inspeccion FROM Tipos_Inspeccion ORDER BY id_Tipo_Inspeccion ASC"
            )
            return cursor.fetchall()
    finally:
        conn.close()


def listar_empleados():
    """Lista los empleados con su nombre completo."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    id_Empleado,
                    CONCAT(primer_Nombre, ' ', primer_Apellido) AS nombre
                FROM Empleados
                ORDER BY nombre ASC
                """
            )
            return cursor.fetchall()
    finally:
        conn.close()


def listar_catalogos_inspeccion():
    """Mantiene compatibilidad si otro archivo llama a los catálogos juntos."""
    return {
        "tipos_inspeccion": listar_tipos_inspeccion(),
        "contratos": listar_contratos(),
        "empleados": listar_empleados(),
    }


def crear_inspeccion(datos: InspeccionCreate):
    """Valida llaves foráneas y guarda una nueva inspección en MySQL."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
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
                raise ValueError("El empleado especificado no existe.")

            cursor.execute(
                "SELECT id_Tipo_Inspeccion FROM Tipos_Inspeccion WHERE id_Tipo_Inspeccion = %s",
                (datos.id_Tipo_Inspeccion,),
            )
            if not cursor.fetchone():
                raise ValueError("El tipo de inspección especificado no existe.")

            sql = """
                INSERT INTO Inspecciones (
                    id_Contrato,
                    id_Empleado,
                    id_Tipo_Inspeccion,
                    kilometraje,
                    nivel_Combustible,
                    observaciones
                ) VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(
                sql,
                (
                    datos.id_Contrato,
                    datos.id_Empleado,
                    datos.id_Tipo_Inspeccion,
                    datos.kilometraje,
                    datos.nivel_Combustible,
                    datos.observaciones,
                ),
            )
            nuevo_id = cursor.lastrowid
        conn.commit()
        return obtener_inspeccion_por_id(nuevo_id)
    except IntegrityError as e:
        conn.rollback()
        if e.args and e.args[0] == 1062:
            raise ValueError("Ya existe una inspección de ese tipo registrada para este contrato.")
        raise ValueError(f"Error de integridad en base de datos: {e}")
    finally:
        conn.close()


def actualizar_inspeccion(id_inspeccion: int, datos: InspeccionUpdate):
    """Actualiza una inspección existente conservando valores anteriores si vienen en None."""
    actual = obtener_inspeccion_por_id(id_inspeccion)
    if not actual:
        raise ValueError("La inspección que intentas editar no existe.")

    nuevo_tipo = (
        datos.id_Tipo_Inspeccion
        if datos.id_Tipo_Inspeccion is not None
        else actual["id_Tipo_Inspeccion"]
    )
    nuevo_km = (
        datos.kilometraje
        if datos.kilometraje is not None
        else actual["kilometraje"]
    )
    nuevo_comb = (
        datos.nivel_Combustible
        if datos.nivel_Combustible is not None
        else actual["nivel_Combustible"]
    )
    nuevas_obs = (
        datos.observaciones
        if datos.observaciones is not None
        else actual["observaciones"]
    )

    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql = """
                UPDATE Inspecciones
                SET id_Tipo_Inspeccion = %s,
                    kilometraje = %s,
                    nivel_Combustible = %s,
                    observaciones = %s
                WHERE id_Inspeccion = %s
            """
            cursor.execute(
                sql,
                (nuevo_tipo, nuevo_km, nuevo_comb, nuevas_obs, id_inspeccion),
            )
        conn.commit()
        return obtener_inspeccion_por_id(id_inspeccion)
    except IntegrityError as e:
        conn.rollback()
        if e.args and e.args[0] == 1062:
            raise ValueError("Ya existe una inspección de ese tipo registrada para este contrato.")
        raise ValueError("No se pudo actualizar: revisa los datos ingresados.")
    finally:
        conn.close()


def eliminar_inspeccion(id_inspeccion: int):
    """Elimina una inspección por ID y devuelve True si se borró algún registro."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "DELETE FROM Inspecciones WHERE id_Inspeccion = %s",
                (id_inspeccion,),
            )
            eliminados = cursor.rowcount
        conn.commit()
        return eliminados > 0
    finally:
        conn.close()