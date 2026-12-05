import pymysql
from app.core.database import execute, fetch_all, fetch_one


def listar_inspecciones(tipo=None):
    sql = """
        SELECT
            i.id_Inspeccion, i.id_Contrato, i.id_Empleado,
            CONCAT(e.primer_Nombre, ' ', e.primer_Apellido) AS nombre_Empleado,
            i.id_Tipo_Inspeccion, ti.nombre_Tipo_Inspeccion,
            i.kilometraje, i.nivel_Combustible, i.observaciones, i.fecha_Hora_Inspeccion
        FROM Inspecciones i
        INNER JOIN Empleados e ON i.id_Empleado = e.id_Empleado
        INNER JOIN Tipos_Inspeccion ti ON i.id_Tipo_Inspeccion = ti.id_Tipo_Inspeccion
    """
    parametros = []
    if tipo and tipo != "TODOS":
        sql += " WHERE ti.nombre_Tipo_Inspeccion = %s"
        parametros.append(tipo)
    sql += " ORDER BY i.id_Inspeccion DESC"
    return fetch_all(sql, parametros)


def obtener_inspeccion_por_id(id_inspeccion):
    return fetch_one("SELECT * FROM Inspecciones WHERE id_Inspeccion = %s", (id_inspeccion,))


def listar_contratos():
    return fetch_all("SELECT id_Contrato, id_Vehiculo, kilometraje_Salida FROM Contratos ORDER BY id_Contrato DESC")


def listar_tipos_inspeccion():
    return fetch_all("SELECT id_Tipo_Inspeccion, nombre_Tipo_Inspeccion FROM Tipos_Inspeccion ORDER BY id_Tipo_Inspeccion")


def listar_empleados():
    return fetch_all("SELECT id_Empleado, CONCAT(primer_Nombre, ' ', primer_Apellido) AS nombre FROM Empleados ORDER BY nombre")


def _validar_kilometraje(id_contrato, kilometraje):
    # El kilometraje no puede ser menor al que tenia el carro cuando salio
    contrato = fetch_one("SELECT kilometraje_Salida FROM Contratos WHERE id_Contrato = %s", (id_contrato,))
    if contrato is None:
        raise ValueError("El contrato especificado no existe.")
    if kilometraje < contrato["kilometraje_Salida"]:
        raise ValueError(f"El kilometraje no puede ser menor al de salida del contrato ({contrato['kilometraje_Salida']} km).")


def _error_integridad(err):
    if err.args[0] == 1062:
        return ValueError("Ya existe una inspección de ese tipo registrada para este contrato.")
    if err.args[0] == 1452:
        return ValueError("El contrato, empleado o tipo de inspección no existe.")
    return ValueError("No se pudo guardar: revisa los datos ingresados.")


def crear_inspeccion(datos):
    _validar_kilometraje(datos.id_Contrato, datos.kilometraje)
    try:
        execute(
            """
            INSERT INTO Inspecciones (id_Contrato, id_Empleado, id_Tipo_Inspeccion, kilometraje, nivel_Combustible, observaciones)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (datos.id_Contrato, datos.id_Empleado, datos.id_Tipo_Inspeccion,
             datos.kilometraje, datos.nivel_Combustible, datos.observaciones),
        )
    except pymysql.err.IntegrityError as err:
        raise _error_integridad(err)


def actualizar_inspeccion(actual, datos):
    # Se mezclan los datos actuales con los que vienen del formulario
    final = {**actual, **datos.model_dump(exclude_none=True)}
    _validar_kilometraje(final["id_Contrato"], final["kilometraje"])
    try:
        execute(
            """
            UPDATE Inspecciones
            SET id_Tipo_Inspeccion = %s, kilometraje = %s, nivel_Combustible = %s, observaciones = %s
            WHERE id_Inspeccion = %s
            """,
            (final["id_Tipo_Inspeccion"], final["kilometraje"], final["nivel_Combustible"],
             final["observaciones"], actual["id_Inspeccion"]),
        )
    except pymysql.err.IntegrityError as err:
        raise _error_integridad(err)


def eliminar_inspeccion(id_inspeccion):
    if obtener_inspeccion_por_id(id_inspeccion) is None:
        return False
    execute("DELETE FROM Inspecciones WHERE id_Inspeccion = %s", (id_inspeccion,))
    return True