"""Funciones necesarias para mimodulo"""

import pymysql

from app.core.database import execute, fetch_all, fetch_one

def seleccionar_vehiculos(desde, hasta, categoria, transmision, limite, paso):
    """Trae todos los vehiculos"""
    return fetch_all(
    """
        SELECT *
        FROM vw_vehiculos_catalogo
        WHERE
            (%s IS NULL OR anio >= %s)
            AND (%s IS NULL OR anio <= %s)
            AND (%s IS NULL OR categoria = %s)
            AND (%s IS NULL OR transmision = %s)
        ORDER BY id_vehiculo ASC
        LIMIT %s OFFSET %s
    """
    , (desde, desde, hasta, hasta, categoria, categoria, transmision, transmision, limite, paso))

def vehiculo_seleccionado(id_vehiculo):
    """Traer información de un vehiculo"""
    try:
        return fetch_one(
            """
                SELECT * FROM vw_vehiculos_catalogo
                WHERE id_Vehiculo = %s
            """
            , (id_vehiculo)
        )
    except pymysql.MySQLError as e:
        return {
            "codigo": e.args[0],
            "mensaje": e.args[1]
        }

def datos_generales():
    """Trae datos generales de la flota para el admin"""
    return fetch_one(
        """
            SELECT count(*) AS total_vehiculos,
            COUNT(CASE WHEN id_Estado = 1 THEN 1 END) AS disponibles,
            COUNT(CASE WHEN id_Estado = 2 THEN 1 END) AS rentados,
            COUNT(CASE WHEN id_Estado = 3 THEN 1 END) AS taller
            FROM Vehiculos; 
        """
    )

def obtener_vehiculo(id_vehiculo):
    """Obtener un vehiculo directamente de la tabla Vehiculos"""
    try:
        vehiculo = fetch_one("SELECT * FROM Vehiculos WHERE id = %s", (id_vehiculo,))
        return vehiculo
    except pymysql.MySQLError as e:
        codigo = e.args[0]
        mensaje = e.args[1]
        return {
            "codigo": codigo,
            "mensaje": mensaje
        }

def insertar_vehiculo(datos):
    """Query para insertar un vehiculo en la bd"""
    try:
        execute(
            """
            INSERT INTO Vehiculos
            (
            id_Version,
            id_Sucursal_Actual,
            id_Estado,
            vin,
            placa,
            numero_Motor,
            color,
            kilometraje_Actual,
            nivel_Combustible_actual,
            tarifa_Personalizada
            )
            VALUES
            (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (datos.id_version,
             datos.id_sucursal_actual,
             datos.id_estado,
             datos.vin,
             datos.placa,
             datos.numero_motor,
             datos.color,
             datos.kilometraje_actual,
             datos.nivel_combustible_actual,
             datos.tarifa_personalizada
            )
        )
        return {
            "codigo": 201,
            "mensaje": "Creado con exito"
        }
    except pymysql.MySQLError as e:
        codigo = e.args[0]
        mensaje = e.args[1]
        return {
            "codigo": codigo,
            "mensaje": mensaje
        }


equivalencias = {
    "id_version": "id_Version",
    "id_sucursal_actual": "id_Sucursal_Actual",
    "id_estado": "id_Estado",
    "numero_motor": "numero_Motor",
    "kilometraje_actual": "kilometraje_Actual",
    "nivel_combustible_actual": "nivel_Combustible_Actual",
    "tarifa_personalizada": "tarifa_Personalizada"
}

def update_vehiculo(id_vehiculo, datos):
    """Actualizar datos de un vehículo"""

    try:
        obtener_vehiculo(id_vehiculo)

        campos = datos.model_dump(exclude_unset=True)

        if not campos:
            return {
                "codigo": 400,
                "mensaje": "No hay datos para actualizar"
            }

        columnas = ", ".join(
            f"{equivalencias.get(campo, campo)} = %s"
            for campo in campos
        )

        valores = tuple(campos.values()) + (id_vehiculo,)

        execute(
            f"UPDATE Vehiculos SET {columnas} WHERE id_Vehiculo = %s",
            valores
        )

        return {
                "codigo": 200,
                "mensaje": "Vehículo actualizado correctamente"
                }

    except pymysql.MySQLError as e:
        return {
            "codigo": e.args[0],
            "mensaje": e.args[1]
        }

def delete_vehiculo(id_vehiculo):
    """Eliminar un vehiculo de la base de datos"""
    try:
        execute(
            """
                DELETE FROM Vehiculos WHERE id_Vehiculo = %s
            """,
            id_vehiculo
        )
        return {
            "codigo": 204,
            "mensaje": "eliminado con exito"
        }
    except pymysql.MySQLError as e:
        return {
            "codigo": e.args[0],
            "mensaje": e.args[1]
        }
