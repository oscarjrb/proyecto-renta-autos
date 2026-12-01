"""Schemas de validación para el modulo de administracion de la flota de vehivulos"""

from decimal import Decimal
from pydantic import BaseModel, Field

# READ VEHICULOS (ADMIN/USERS)

class FlotaQuery(BaseModel):
    """schema de validacion para la pagina de flota de vehiculos"""
    desde: str | None = None
    hasta: str | None = None
    categoria: str | None = None
    transmision: str | None = None
    limite: int = Field(default=12, ge=1, le=24)
    paso: int = Field(default=0, ge=0)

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
    vin: str | None = None
    color: str | None = None

class FlotaResponse(BaseModel):
    """Respuesta para la pagina de flota de vehiculos"""
    vehiculos: list[CardResponse]
    total: int

#CRUD DE VEHICULOS (ADMIN)

class AdminResumen(BaseModel):
    """Resumen de datos para el admin"""
    total_vehiculos: int
    disponibles: int #1
    rentados: int #2
    taller: int #3

#que se desplegue un menu con opciones y que me mande el id de cada uno
class AgregarVehiculo(BaseModel):
    """validar datos para ingresar un vehiculo"""
    id_version: int
    id_sucursal_actual: int
    id_estado: int
    vin: str = Field(min_length=17, max_length=17)
    placa: str = Field(min_length=5, max_length=10)
    numero_motor: str = Field(min_length=4, max_length=25)
    color: str
    kilometraje_actual: Decimal = Field(ge=0)
    nivel_combustible_actual: Decimal = Field(default=Decimal("100.00"), ge=0, le=100)
    tarifa_personalizada: Decimal | None = Field(default=None, gt=0)

class ActualizarVehiculo(BaseModel):
    """Validacion para actualizaciones de vehiculo"""
    id_version: int | None = None
    id_sucursal_actual: int | None = None
    id_estado: int | None = None
    vin: str | None = Field(default=None, min_length=17, max_length=17)
    placa: str | None = Field(default=None, min_length=5, max_length=10)
    numero_motor: str | None = Field(default=None, min_length=4, max_length=25)
    color: str | None = None
    kilometraje_actual: Decimal | None = Field(default=None, ge=0)
    nivel_combustible_actual: Decimal | None = Field(default=None, ge=0, le=100)
    tarifa_personalizada: Decimal | None = Field(default=None, gt=0)

class VehiculosResponses(BaseModel):
    """mensaje de retorno al agregar un vehiculo con exito"""
    codigo: int
    mensaje: str


class OpcionSelect(BaseModel):
    """Elemento para poblar un select"""
    id: int
    nombre: str


class CatalogoSelectResponse(BaseModel):
    """Respuesta de los catalogos para los selects"""
    opciones: list[OpcionSelect]

from datetime import date


class AdminVehiculoResponse(BaseModel):
    id_vehiculo: int
    id_version: int
    id_sucursal_actual: int
    id_estado: int
    vin: str
    placa: str
    numero_motor: str
    color: str
    kilometraje_actual: Decimal
    nivel_combustible_actual: Decimal
    tarifa_personalizada: Decimal | None = None
    marca: str
    modelo: str
    anio: int
    categoria: str
    transmision: str
    combustible: str
    disponibilidad: str
    tarifa_diaria: Decimal


class AdminVehiculosResponse(BaseModel):
    vehiculos: list[AdminVehiculoResponse]
    total: int


class MantenimientoCreate(BaseModel):
    id_vehiculo: int
    tipo_servicio: str = Field(min_length=3, max_length=100)
    fecha_programada: date
    kilometraje_programado: Decimal | None = Field(default=None, ge=0)
    notas: str | None = None


class MantenimientoResponse(BaseModel):
    id_mantenimiento: int
    id_vehiculo: int
    placa: str
    marca: str
    modelo: str
    tipo_servicio: str
    fecha_programada: date
    kilometraje_programado: Decimal | None = None
    notas: str | None = None
    estado_mantenimiento: str


class MantenimientosResponse(BaseModel):
    mantenimientos: list[MantenimientoResponse]