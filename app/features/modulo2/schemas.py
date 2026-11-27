"""Schemas de validación para el modulo de administracion de la flota de vehivulos"""

from decimal import Decimal
from pydantic import BaseModel, Field

class FlotaQuery(BaseModel):
    """schema de validacion para la pagina de flota de vehiculos"""
    desde: str | None = None
    hasta: str | None = None
    categoria: str | None = None
    transmision: str | None = None
    limite: int = Field(default=12, ge=1, le=24)

class CardResponse(BaseModel):
    """Respuesta para la card de cada vehiculo"""
    id_vehiculo: int
    marca: str
    modelo: str
    anio: int
    categoria: str
    placa: str
    transmision: str
    pasajeros: int
    combustible: str
    disponibilidad: str
    tarifa_diaria: Decimal
    imagen_url: str | None = None

class FlotaResponse(BaseModel):
    """Respuesta para la pagina de flota de vehiculos"""
    vehiculos: list[CardResponse]
    total: int
