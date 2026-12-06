from pymysql.cursors import DictCursor
from pymysql.err import IntegrityError
from app.core.database import get_connection
from .schemas import CrearInspeccion, ActualizarInspeccion

TIPOS_PERMITIDOS = {"salida", "retorno"}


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


def _expresion_nombre_cliente(cols_cli: set[str], alias: str = "cli") -> str:
    """Construye una expresión SQL compatible con las columnas presentes en Clientes."""
    if not cols_cli:
        return "NULL"

    partes = []
    for col in ("primer_nombre", "segundo_nombre", "nombre", "primer_apellido", "segundo_apellido", "apellido"):
        if col in cols_cli:
            partes.append(f"COALESCE({alias}.{col}, '')")

    if partes:
        concat_expr = f"TRIM(CONCAT_WS(' ', {', '.join(partes)}))"
        if "razon_social" in cols_cli:
            return f"COALESCE(NULLIF({concat_expr}, ''), {alias}.razon_social, 'Sin cliente')"
        return f"COALESCE(NULLIF({concat_expr}, ''), 'Sin cliente')"

    if "razon_social" in cols_cli:
        return f"COALESCE({alias}.razon_social, 'Sin cliente')"

    return "'Sin cliente'"


def _validar_tipo_permitido(cursor, id_tipo_inspeccion: int):
    cursor.execute(
        "SELECT id_Tipo_Inspeccion, nombre_Tipo_Inspeccion FROM Tipos_Inspeccion WHERE id_Tipo_Inspeccion = %s",
        (id_tipo_inspeccion,),
    )
    fila = cursor.fetchone()
    if not fila:
        raise ValueError("El tipo de inspección especificado no existe.")
    nombre_tipo = str(fila.get("nombre_Tipo_Inspeccion") or "").strip().lower()
    if nombre_tipo not in TIPOS_PERMITIDOS:
        raise ValueError("Solo se permiten inspecciones de tipo Salida o Retorno.")


def listar_inspecciones():
    """Devuelve todas las inspecciones de Salida y Retorno con empleado, cliente y silueta."""
    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            cols_cli = _obtener_columnas_tabla(cursor, "Clientes")
            cols_con = _obtener_columnas_tabla(cursor, "Contratos")
            expr_cliente = _expresion_nombre_cliente(cols_cli, "cli")

            join_cliente = ""
            if "id_cliente" in cols_con and cols_cli:
                join_cliente = "LEFT JOIN Clientes cli ON c.id_Cliente = cli.id_Cliente"

            consulta = f"""
                SELECT
                    i.id_Inspeccion,
                    i.id_Contrato,
                    {expr_cliente} AS nombre_Cliente,
                    i.id_Empleado,
                    CONCAT(e.primer_Nombre, ' ', e.primer_Apellido) AS nombre_Empleado,
                    i.id_Tipo_Inspeccion,
                    ti.nombre_Tipo_Inspeccion,
                    i.kilometraje,
                    i.nivel_Combustible,
                    i.observaciones,
                    i.marcas_danos,
                    i.fecha_Hora_Inspeccion,
                    m.nombre_Modelo,
                    m.tipo_Carroceria
                FROM Inspecciones i
                INNER JOIN Empleados e ON i.id_Empleado = e.id_Empleado
                INNER JOIN Tipos_Inspeccion ti ON i.id_Tipo_Inspeccion = ti.id_Tipo_Inspeccion
                LEFT JOIN Contratos c ON i.id_Contrato = c.id_Contrato
                {join_cliente}
                LEFT JOIN Vehiculos v ON c.id_Vehiculo = v.id_Vehiculo
                LEFT JOIN Versiones ver ON v.id_Version = ver.id_Version
                LEFT JOIN Modelos m ON ver.id_Modelo = m.id_Modelo
                WHERE LOWER(TRIM(ti.nombre_Tipo_Inspeccion)) IN ('salida', 'retorno')
                ORDER BY i.id_Inspeccion DESC
            """
            cursor.execute(consulta)
            filas = cursor.fetchall()
            for fila in filas:
                fila["clave_silueta"] = _normalizar_silueta(fila.get("tipo_Carroceria"))
                if not fila.get("nombre_Cliente"):
                    fila["nombre_Cliente"] = "Sin cliente"
            return filas
    finally:
        conexion.close()


def obtener_inspeccion_por_id(id_inspeccion: int):
    """Busca una inspección por su ID junto con cliente, empleado, vehículo y silueta."""
    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            cols_cli = _obtener_columnas_tabla(cursor, "Clientes")
            cols_con = _obtener_columnas_tabla(cursor, "Contratos")
            expr_cliente = _expresion_nombre_cliente(cols_cli, "cli")

            join_cliente = ""
            if "id_cliente" in cols_con and cols_cli:
                join_cliente = "LEFT JOIN Clientes cli ON c.id_Cliente = cli.id_Cliente"

            consulta = f"""
                SELECT
                    i.*,
                    {expr_cliente} AS nombre_Cliente,
                    CONCAT(e.primer_Nombre, ' ', e.primer_Apellido) AS nombre_Empleado,
                    ti.nombre_Tipo_Inspeccion,
                    m.nombre_Modelo,
                    m.tipo_Carroceria
                FROM Inspecciones i
                LEFT JOIN Empleados e ON i.id_Empleado = e.id_Empleado
                LEFT JOIN Tipos_Inspeccion ti ON i.id_Tipo_Inspeccion = ti.id_Tipo_Inspeccion
                LEFT JOIN Contratos c ON i.id_Contrato = c.id_Contrato
                {join_cliente}
                LEFT JOIN Vehiculos v ON c.id_Vehiculo = v.id_Vehiculo
                LEFT JOIN Versiones ver ON v.id_Version = ver.id_Version
                LEFT JOIN Modelos m ON ver.id_Modelo = m.id_Modelo
                WHERE i.id_Inspeccion = %s
                LIMIT 1
            """
            cursor.execute(consulta, (id_inspeccion,))
            fila = cursor.fetchone()
            if fila:
                fila["clave_silueta"] = _normalizar_silueta(fila.get("tipo_Carroceria"))
                if not fila.get("nombre_Cliente"):
                    fila["nombre_Cliente"] = "Sin cliente"
            return fila
    finally:
        conexion.close()


def obtener_rol_usuario_bd(id_usuario=None, correo=None) -> str:
    """Obtiene el nombre de rol desde la tabla Roles sin depender de IDs fijos."""
    if not id_usuario and not correo:
        return ""

    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            cols_u = _obtener_columnas_tabla(cursor, "Usuarios")
            condicion = ""
            params = ()

            if id_usuario and "id_usuario" in cols_u:
                condicion = "WHERE u.id_Usuario = %s"
                params = (id_usuario,)
            elif correo and "correo_acceso" in cols_u:
                condicion = "WHERE LOWER(u.correo_Acceso) = LOWER(%s)"
                params = (correo,)
            else:
                return ""

            cursor.execute(
                f"""
                SELECT r.nombre_Rol
                FROM Usuarios u
                LEFT JOIN Roles r ON u.id_Rol = r.id_Rol
                {condicion}
                LIMIT 1
                """,
                params,
            )
            fila = cursor.fetchone()
            return str((fila or {}).get("nombre_Rol") or "").strip().lower()
    finally:
        conexion.close()


def obtener_empleado_sesion(id_empleado=None, id_usuario=None, correo=None, nombre_sesion=None):
    """Obtiene los datos del empleado asociado a la sesión actual (o nombre de respaldo)."""
    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            columnas = _obtener_columnas_tabla(cursor, "Empleados")

            if id_empleado:
                cursor.execute(
                    """
                    SELECT
                        id_Empleado,
                        CONCAT(primer_Nombre, ' ', primer_Apellido) AS nombre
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
                        CONCAT(primer_Nombre, ' ', primer_Apellido) AS nombre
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
                        CONCAT(primer_Nombre, ' ', primer_Apellido) AS nombre
                    FROM Empleados
                    WHERE LOWER(correo) = LOWER(%s)
                    LIMIT 1
                    """,
                    (correo,),
                )
                fila = cursor.fetchone()
                if fila:
                    return fila

            if nombre_sesion:
                cursor.execute(
                    """
                    SELECT
                        id_Empleado,
                        CONCAT(primer_Nombre, ' ', primer_Apellido) AS nombre
                    FROM Empleados
                    WHERE LOWER(TRIM(CONCAT(primer_Nombre, ' ', primer_Apellido))) = LOWER(TRIM(%s))
                    LIMIT 1
                    """,
                    (nombre_sesion,),
                )
                fila = cursor.fetchone()
                if fila:
                    return fila

        if nombre_sesion:
            return {"id_Empleado": None, "nombre": str(nombre_sesion).strip()}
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
                """
                SELECT id_Tipo_Inspeccion, nombre_Tipo_Inspeccion
                FROM Tipos_Inspeccion
                WHERE LOWER(TRIM(nombre_Tipo_Inspeccion)) IN ('salida', 'retorno')
                ORDER BY id_Tipo_Inspeccion ASC
                """
            )
            return cursor.fetchall()
    finally:
        conexion.close()


def listar_empleados(solo_inspectores: bool = False):
    conexion = get_connection()
    try:
        with _cursor_diccionario(conexion) as cursor:
            cols_emp = _obtener_columnas_tabla(cursor, "Empleados")
            condicion = ""
            params = ()

            if solo_inspectores:
                if "id_usuario" in cols_emp:
                    condicion = """
                        INNER JOIN Usuarios u ON e.id_Usuario = u.id_Usuario
                        LEFT JOIN Roles r ON u.id_Rol = r.id_Rol
                        WHERE LOWER(COALESCE(r.nombre_Rol, '')) LIKE %s
                    """
                    params = ("%inspect%",)
                elif "rol" in cols_emp:
                    condicion = "WHERE LOWER(e.rol) LIKE %s"
                    params = ("%inspect%",)
                elif "cargo" in cols_emp:
                    condicion = "WHERE LOWER(e.cargo) LIKE %s"
                    params = ("%inspect%",)
                elif "puesto" in cols_emp:
                    condicion = "WHERE LOWER(e.puesto) LIKE %s"
                    params = ("%inspect%",)

            consulta = f"""
                SELECT
                    e.id_Empleado,
                    CONCAT(e.primer_Nombre, ' ', e.primer_Apellido) AS nombre
                FROM Empleados e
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

            _validar_tipo_permitido(cursor, datos.id_Tipo_Inspeccion)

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
            _validar_tipo_permitido(cursor, nuevo_tipo)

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