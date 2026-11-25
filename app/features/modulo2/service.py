"""Funciones necesarias para mimodulo"""

from app.core.database import fetch_all

def seleccionar_vehiculos(desde, hasta, categoria, transmision, limite):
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
        LIMIT %s
    """
    , (desde, desde, hasta, hasta, categoria, categoria, transmision, transmision, limite))
