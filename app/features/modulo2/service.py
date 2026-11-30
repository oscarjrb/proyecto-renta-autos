"""Funciones necesarias para mimodulo"""

import pymysql

from app.core.database import (
    execute,
    fetch_all,
    fetch_one,
    get_connection
)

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
            , (id_vehiculo,)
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
        SELECT
            COUNT(*) AS total_vehiculos,

            COUNT(
                CASE WHEN ev.nombre_Estado = 'Disponible'
                THEN 1 END
            ) AS disponibles,

            COUNT(
                CASE WHEN ev.nombre_Estado = 'Alquilado'
                THEN 1 END
            ) AS rentados,

            COUNT(
                CASE WHEN ev.nombre_Estado = 'Mantenimiento'
                THEN 1 END
            ) AS taller

        FROM Vehiculos v
        INNER JOIN Estados_Vehiculo ev
            ON v.id_Estado = ev.id_Estado;
        """
    )

def obtener_vehiculo(id_vehiculo):
    """Obtener un vehiculo directamente de la tabla Vehiculos"""
    try:
        vehiculo = fetch_one("SELECT * FROM Vehiculos WHERE id_Vehiculo = %s", (id_vehiculo,))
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
        vehiculo = obtener_vehiculo(id_vehiculo)
        if vehiculo is None:
            return {
                "codigo": 404,
                "mensaje": "Vehículo no encontrado"
            }
        if isinstance(vehiculo, dict) and "codigo" in vehiculo:
            return vehiculo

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
            (id_vehiculo,)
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

def obtener_categorias():
    """Obtener todas las categorias de vehiculos"""
    return fetch_all(
        """
        SELECT
            id_Categoria_Vehiculo AS id,
            nombre_Categoria_Vehiculo AS nombre
        FROM Categorias_Vehiculo
        ORDER BY nombre_Categoria_Vehiculo
        """
    )


def obtener_transmisiones():
    """Obtener todos los tipos de transmision"""
    return fetch_all(
        """
        SELECT
            id_Transmision AS id,
            nombre_Transmision AS nombre
        FROM Tipos_Transmision
        ORDER BY nombre_Transmision
        """
    )


def obtener_estados_vehiculo():
    """Obtener todos los estados de los vehiculos"""
    return fetch_all(
        """
        SELECT
            id_Estado AS id,
            nombre_Estado AS nombre
        FROM Estados_Vehiculo
        ORDER BY nombre_Estado
        """
    )

def obtener_vehiculos_admin():
    """Obtener todos los datos de vehículos para administración"""
    return fetch_all(
        """
        SELECT
            v.id_Vehiculo AS id_vehiculo,
            v.id_Version AS id_version,
            v.id_Sucursal_Actual AS id_sucursal_actual,
            v.id_Estado AS id_estado,

            v.vin,
            v.placa,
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

        INNER JOIN Versiones ve
            ON v.id_Version = ve.id_Version

        INNER JOIN Modelos mo
            ON ve.id_Modelo = mo.id_Modelo

        INNER JOIN Marcas ma
            ON mo.id_Marca = ma.id_Marca

        INNER JOIN Categorias_Vehiculo cv
            ON ve.id_Categoria_Vehiculo = cv.id_Categoria_Vehiculo

        INNER JOIN Tipos_Transmision tt
            ON ve.id_Transmision = tt.id_Transmision

        INNER JOIN Tipos_Combustible tc
            ON ve.id_Combustible = tc.id_Combustible

        INNER JOIN Estados_Vehiculo ev
            ON v.id_Estado = ev.id_Estado

        ORDER BY v.id_Vehiculo ASC;
        """
    )


def obtener_versiones():
    """Obtener versiones para el formulario de vehículos"""
    return fetch_all(
        """
        SELECT
            ve.id_Version AS id,
            CONCAT(
                ma.nombre_Marca, ' ',
                mo.nombre_Modelo, ' - ',
                ve.nombre_Version, ' (',
                ve.anio, ')'
            ) AS nombre

        FROM Versiones ve

        INNER JOIN Modelos mo
            ON ve.id_Modelo = mo.id_Modelo

        INNER JOIN Marcas ma
            ON mo.id_Marca = ma.id_Marca

        ORDER BY ma.nombre_Marca, mo.nombre_Modelo, ve.anio;
        """
    )


def obtener_sucursales():
    """Obtener sucursales para el formulario"""
    return fetch_all(
        """
        SELECT
            id_Sucursal AS id,
            nombre_Sucursal AS nombre
        FROM Sucursales
        ORDER BY nombre_Sucursal;
        """
    )


def obtener_mantenimientos():
    """Obtener los mantenimientos registrados"""
    return fetch_all(
        """
        SELECT
            mt.id_Mantenimiento AS id_mantenimiento,
            mt.id_Vehiculo AS id_vehiculo,
            v.placa,
            ma.nombre_Marca AS marca,
            mo.nombre_Modelo AS modelo,
            mt.tipo_Servicio AS tipo_servicio,
            mt.fecha_Programada AS fecha_programada,
            mt.kilometraje_Programado AS kilometraje_programado,
            mt.notas,
            mt.estado_Mantenimiento AS estado_mantenimiento

        FROM Mantenimientos mt

        INNER JOIN Vehiculos v
            ON mt.id_Vehiculo = v.id_Vehiculo

        INNER JOIN Versiones ve
            ON v.id_Version = ve.id_Version

        INNER JOIN Modelos mo
            ON ve.id_Modelo = mo.id_Modelo

        INNER JOIN Marcas ma
            ON mo.id_Marca = ma.id_Marca

        ORDER BY mt.fecha_Programada ASC;
        """
    )


def insertar_mantenimiento(datos):
    """Registrar mantenimiento y actualizar estado del vehículo"""
    conn = get_connection()

    try:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT id_Estado
                FROM Estados_Vehiculo
                WHERE nombre_Estado = 'Mantenimiento'
                LIMIT 1;
                """
            )

            estado = cur.fetchone()

            if estado is None:
                return {
                    "codigo": 400,
                    "mensaje": "No existe el estado Mantenimiento"
                }

            cur.execute(
                """
                SELECT id_Vehiculo
                FROM Vehiculos
                WHERE id_Vehiculo = %s
                FOR UPDATE;
                """,
                (datos.id_vehiculo,)
            )

            vehiculo = cur.fetchone()

            if vehiculo is None:
                return {
                    "codigo": 404,
                    "mensaje": "Vehículo no encontrado"
                }

            cur.execute(
                """
                INSERT INTO Mantenimientos (
                    id_Vehiculo,
                    tipo_Servicio,
                    fecha_Programada,
                    kilometraje_Programado,
                    notas
                )
                VALUES (%s, %s, %s, %s, %s);
                """,
                (
                    datos.id_vehiculo,
                    datos.tipo_servicio,
                    datos.fecha_programada,
                    datos.kilometraje_programado,
                    datos.notas
                )
            )

            cur.execute(
                """
                UPDATE Vehiculos
                SET id_Estado = %s
                WHERE id_Vehiculo = %s;
                """,
                (estado["id_Estado"], datos.id_vehiculo)
            )

        conn.commit()

        return {
            "codigo": 201,
            "mensaje": "Mantenimiento programado correctamente"
        }

    except pymysql.MySQLError as e:
        conn.rollback()

        return {
            "codigo": e.args[0],
            "mensaje": e.args[1]
        }

    finally:
        conn.close()
