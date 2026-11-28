"""Modulo 4 - Validacion de datos y esquemas"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional
from pydantic import BaseModel, Field

FORMATO_FECHA = "%Y-%m-%dT%H:%M"

class ErrorCotizacion(Exception):
    """Error esperado de las reglas del negocio (se muestra al usuario)."""

# --- Modelos para las rutas JSON ---
class ErrorResponse(BaseModel):
    error: str

class ClienteQuery(BaseModel):
    rtn: str = Field(min_length=1, max_length=20, description="RTN del cliente")

class ClienteResponse(BaseModel):
    id: int
    nombre: str
    rtn: str
    exonerado: bool = Field(description="Indica si esta exonerado de ISV")
    licencia_vence: Optional[str] = Field(None, description="Fecha vencimiento YYYY-MM-DD")
    tarjeta: Optional[str] = Field(None, description="Ultimos 4 digitos de su tarjeta")

class VehiculosQuery(BaseModel):
    inicio: str = Field(description="Fecha/hora salida YYYY-MM-DDTHH:MM")
    fin: str = Field(description="Fecha/hora devolucion YYYY-MM-DDTHH:MM")
    categoria: Optional[str] = Field(
        default=None,
        description="Nombre de categoria de vehiculo (ej. SUV, Sedan, Pickup)",
    )

class VehiculoDisponible(BaseModel):
    id: int
    descripcion: str
    categoria: str
    placa: str
    color: str
    transmision: str
    pasajeros: int
    gama: str
    sucursal: str
    tarifa_dia: float
    deposito: float

class VehiculosResponse(BaseModel):
    dias: int = Field(description="Dias de renta (minimo 1)")
    vehiculos: list[VehiculoDisponible]

# --- Datos del formulario HTML ---
@dataclass
class SolicitudCotizacion:
    id_cliente: int
    id_vehiculo: int
    id_sucursal_devolucion: int
    inicio: datetime
    fin: datetime

def parsear_fechas(inicio_txt, fin_txt):
    # Convierte el texto de fecha/hora a datetime y revisa que sea valido
    try:
        inicio = datetime.strptime(inicio_txt, FORMATO_FECHA)
        fin = datetime.strptime(fin_txt, FORMATO_FECHA)
    except (ValueError, TypeError):
        raise ErrorCotizacion("Indica la fecha y hora de salida y de devolucion.")

    # 5 minutos de margen por si el reloj del navegador esta un poco atrasado
    limite_pasado = datetime.now() - timedelta(minutes=5)
    if inicio < limite_pasado:
        raise ErrorCotizacion("La fecha de salida no puede estar en el pasado.")
    if fin <= inicio:
        raise ErrorCotizacion("La devolucion debe ser posterior a la salida.")
    return inicio, fin

def leer_solicitud_formulario(form):
    # Lee los campos del formulario HTML y los convierte a numeros y fechas
    try:
        id_cliente = int(form.get("id_cliente", ""))
        id_vehiculo = int(form.get("id_vehiculo", ""))
        id_sucursal = int(form.get("id_sucursal_devolucion", ""))
    except (TypeError, ValueError):
        raise ErrorCotizacion(
            "Faltan datos: selecciona cliente, vehiculo y sucursal de devolucion."
        )

    inicio, fin = parsear_fechas(form.get("inicio", ""), form.get("fin", ""))

    return SolicitudCotizacion(
        id_cliente=id_cliente,
        id_vehiculo=id_vehiculo,
        id_sucursal_devolucion=id_sucursal,
        inicio=inicio,
        fin=fin,
    )