import pymysql
from app.core.database import execute, fetch_all, fetch_one

EQUIVALENCIAS = {
    "id_version": "id_Version",
    "vin": "vin",
    "placa": "placa",
    "color": "color",
    "id_sucursal_actual": "id_Sucursal_Actual",
    "id_estado": "id_Estado",
    "numero_motor": "numero_Motor",
    "kilometraje_actual": "kilometraje_Actual",
    "nivel_combustible_actual": "nivel_Combustible_Actual",
    "tarifa_personalizada": "tarifa_Personalizada",
}


def _error_sql(err):
    # Solo es un traductor de errores de MySQL para saber que pasa
    numero = err.args[0]
    if numero == 1062:
        return {"codigo": 409, "mensaje": "Ya existe un vehículo con ese VIN, placa o número de motor."}
    if numero == 1451:
        return {"codigo": 409, "mensaje": "No se puede eliminar: el vehículo tiene contratos asociados."}
    if numero == 1452:
        return {"codigo": 400, "mensaje": "La versión, sucursal o estado seleccionado no existe."}
    return {"codigo": 500, "mensaje": f"Error de base de datos: {err.args[1]}"}


def seleccionar_vehiculos(desde, hasta, categoria, transmision, limite, paso):
    return fetch_all(
        """
        SELECT *
        FROM vw_vehiculos_catalogo
        WHERE (%s IS NULL OR anio >= %s)
          AND (%s IS NULL OR anio <= %s)
          AND (%s IS NULL OR categoria = %s)
          AND (%s IS NULL OR transmision = %s)
        ORDER BY id_vehiculo ASC
        LIMIT %s OFFSET %s
        """,
        (desde, desde, hasta, hasta, categoria, categoria, transmision, transmision, limite, paso),
    )


def datos_generales():
    return fetch_one(
        """
        SELECT
            COUNT(*) AS total_vehiculos,
            COUNT(CASE WHEN ev.nombre_Estado = 'Disponible' THEN 1 END) AS disponibles,
            COUNT(CASE WHEN ev.nombre_Estado = 'Alquilado' THEN 1 END) AS rentados,
            COUNT(CASE WHEN ev.nombre_Estado = 'Mantenimiento' THEN 1 END) AS taller
        FROM Vehiculos v
        INNER JOIN Estados_Vehiculo ev ON v.id_Estado = ev.id_Estado
        """
    )


def existe_vehiculo(id_vehiculo):
    return fetch_one("SELECT 1 FROM Vehiculos WHERE id_Vehiculo = %s", (id_vehiculo,)) is not None


def insertar_vehiculo(datos):
    try:
        execute(
            """
            INSERT INTO Vehiculos (
                id_Version, id_Sucursal_Actual, id_Estado, vin, placa,
                numero_Motor, color, kilometraje_Actual, nivel_Combustible_Actual, tarifa_Personalizada
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                datos.id_version, datos.id_sucursal_actual, datos.id_estado,
                datos.vin, datos.placa, datos.numero_motor, datos.color,
                datos.kilometraje_actual, datos.nivel_combustible_actual, datos.tarifa_personalizada,
            ),
        )
        return {"codigo": 201, "mensaje": "Vehículo creado correctamente"}
    except pymysql.MySQLError as err:
        return _error_sql(err)


def update_vehiculo(id_vehiculo, datos):
    if not existe_vehiculo(id_vehiculo):
        return {"codigo": 404, "mensaje": "Vehículo no encontrado"}
    try:
        campos = datos.model_dump(exclude_unset=True)
        if not campos:
            return {"codigo": 400, "mensaje": "No hay datos para actualizar"}

        # Solo se actualizan los campos que mando el formulario.
        sets = ", ".join(f"{EQUIVALENCIAS[k]} = %s" for k in campos)
        execute(f"UPDATE Vehiculos SET {sets} WHERE id_Vehiculo = %s", tuple(campos.values()) + (id_vehiculo,))
        return {"codigo": 200, "mensaje": "Vehículo actualizado correctamente"}
    except pymysql.MySQLError as err:
        return _error_sql(err)


def delete_vehiculo(id_vehiculo):
    if not existe_vehiculo(id_vehiculo):
        return {"codigo": 404, "mensaje": "Vehículo no encontrado"}
    try:
        execute("DELETE FROM Vehiculos WHERE id_Vehiculo = %s", (id_vehiculo,))
        return {"codigo": 200, "mensaje": "Vehículo eliminado correctamente"}
    except pymysql.MySQLError as err:
        return _error_sql(err)


def obtener_categorias():
    return fetch_all("SELECT id_Categoria_Vehiculo AS id, nombre_Categoria_Vehiculo AS nombre FROM Categorias_Vehiculo ORDER BY nombre_Categoria_Vehiculo")


def obtener_transmisiones():
    return fetch_all("SELECT id_Transmision AS id, nombre_Transmision AS nombre FROM Tipos_Transmision ORDER BY nombre_Transmision")


def obtener_estados_vehiculo():
    return fetch_all("SELECT id_Estado AS id, nombre_Estado AS nombre FROM Estados_Vehiculo ORDER BY nombre_Estado")


def obtener_vehiculos_admin():
    return fetch_all(
        """
        SELECT
            v.id_Vehiculo AS id_vehiculo,
            v.id_Version AS id_version,
            v.id_Sucursal_Actual AS id_sucursal_actual,
            v.id_Estado AS id_estado,
            v.vin, v.placa,
            v.numero_Motor AS numero_motor,
            v.color,
            v.kilometraje_Actual AS kilometraje_actual,
            v.nivel_Combustible_Actual AS nivel_combustible_actual,
            v.tarifa_Personalizada AS tarifa_personalizada,
            ma.nombre_Marca AS marca,
            mo.nombre_Modelo AS modelo,
            ve.anio,
            cv.nombre_Categoria_Vehiculo AS categoria,
            tt.nombre_Transmision AS transmision,
            tc.nombre_Combustible AS combustible,
            ev.nombre_Estado AS disponibilidad,
            ve.tarifa_Diaria AS tarifa_diaria
        FROM Vehiculos v
        INNER JOIN Versiones ve ON v.id_Version = ve.id_Version
        INNER JOIN Modelos mo ON ve.id_Modelo = mo.id_Modelo
        INNER JOIN Marcas ma ON mo.id_Marca = ma.id_Marca
        INNER JOIN Categorias_Vehiculo cv ON ve.id_Categoria_Vehiculo = cv.id_Categoria_Vehiculo
        INNER JOIN Tipos_Transmision tt ON ve.id_Transmision = tt.id_Transmision
        INNER JOIN Tipos_Combustible tc ON ve.id_Combustible = tc.id_Combustible
        INNER JOIN Estados_Vehiculo ev ON v.id_Estado = ev.id_Estado
        ORDER BY v.id_Vehiculo ASC
        """
    )


def obtener_versiones():
    return fetch_all(
        """
        SELECT
            ve.id_Version AS id,
            CONCAT(ma.nombre_Marca, ' ', mo.nombre_Modelo, ' - ', ve.nombre_Version, ' (', ve.anio, ')') AS nombre
        FROM Versiones ve
        INNER JOIN Modelos mo ON ve.id_Modelo = mo.id_Modelo
        INNER JOIN Marcas ma ON mo.id_Marca = ma.id_Marca
        ORDER BY ma.nombre_Marca, mo.nombre_Modelo, ve.anio
        """
    )


def obtener_sucursales():
    return fetch_all("SELECT id_Sucursal AS id, nombre_Sucursal AS nombre FROM Sucursales ORDER BY nombre_Sucursal")


def poner_en_mantenimiento(id_vehiculo):
    if not existe_vehiculo(id_vehiculo):
        return {"codigo": 404, "mensaje": "Vehículo no encontrado"}
    try:
        execute(
            """
            UPDATE Vehiculos
            SET id_Estado = (SELECT id_Estado FROM Estados_Vehiculo WHERE nombre_Estado = 'Mantenimiento')
            WHERE id_Vehiculo = %s
            """,
            (id_vehiculo,),
        )
        return {"codigo": 200, "mensaje": "Mantenimiento agendado correctamente"}
    except pymysql.MySQLError as err:
        return _error_sql(err)