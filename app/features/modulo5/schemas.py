from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field


class CrearInspeccion(BaseModel):
    id_Contrato: int = Field(..., gt=0)
    id_Empleado: int = Field(..., gt=0)
    id_Tipo_Inspeccion: int = Field(..., gt=0)
    kilometraje: Decimal = Field(..., ge=0)
    nivel_Combustible: Decimal = Field(..., ge=0, le=100)
    observaciones: Optional[str] = None
    marcas_danos: Optional[str] = None


class ActualizarInspeccion(BaseModel):
    id_Tipo_Inspeccion: Optional[int] = Field(None, gt=0)
    kilometraje: Optional[Decimal] = Field(None, ge=0)
    nivel_Combustible: Optional[Decimal] = Field(None, ge=0, le=100)
    observaciones: Optional[str] = None
    marcas_danos: Optional[str] = None
