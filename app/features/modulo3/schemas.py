from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

class ClienteBase(BaseModel):
    id_Usuario: Optional[int] = Field(default=None, gt=0)
    id_Tipo_Cliente: int = Field(..., gt=0)
    id_Estado_Cliente: int = Field(..., gt=0)
    rtn: str = Field(..., min_length=1, max_length=14)
    primer_Nombre: str = Field (..., min_length=1, max_length=100)
    segundo_Nombre: Optional [str] = Field(default=None, max_length=100)
    primer_Apellido: str = Field(..., min_length=1, max_length=100)
    segundo_Apellido: Optional [str] = Field(default=None, max_length=100)
    genero: Literal["F", "M"]
    telefono: str= Field(..., min_length=1, max_length=30)
    correo: str= Field(..., min_length=1, max_length=150)
    es_Exonerado: bool = False
    codigo_Constancia_Exonerado: Optional[str] = Field(default=None, max_length=50)
    codigo_Registro_SAG: Optional[str] = Field(default=None, max_length=50)

    @field_validator("genero", mode="before")
    @classmethod
    def normalizar_genero(cls, valor):
        if isinstance(valor, str):
            return valor.strip().upper()
            return valor

    @field_validator(
    "rtn",
    "primer_Nombre",
    "segundo_Nombre",
    "primer_Apellido",
    "segundo_Apellido",
    "telefono",
    "correo",
    "codigo_Constancia_Exonerado",
    "codigo_Registro_SAG",
    mode="before"
    )

    @classmethod
    def limpiar_texto(cls, valor):
        if isinstance(valor, str):
            limpio = valor.strip()
            return limpio if limpio != "" else None
        return valor

    @model_validator(mode="after")
    def validar_exoneracion(self):
        if self.es_Exonerado and not self.codigo_Constancia_Exonerado:
            raise ValueError(
                "si es_Exonerado es verdadero, debe indicar codigo_Constancia_Exonerado."
            )
        return self

class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(BaseModel):
    id_Usuario: Optional[int] = Field(default=None, gt=0)
    id_Tipo_Cliente: Optional[int] = Field(default=None, gt=0)
    id_Estado_Cliente: Optional[int] = Field(default=None, gt=0)
    rtn: Optional[str] = Field(default=None, min_length=1, max_length=14)
    primer_Nombre: Optional[str] = Field(default=None, min_length=1, max_length=100)
    segundo_Nombre: Optional[str] = Field(default=None, max_length=100)
    primer_Apellido: Optional[str] = Field(default=None, min_length=1, max_length=100)
    segundo_Apellido: Optional[str] = Field(default=None, max_length=100)
    genero: Optional[Literal["F", "M"]] = None
    telefono: Optional[str] = Field(default=None, min_length=1, max_length=30)
    correo: Optional[str] = Field(default=None, min_length=1, max_length=150)
    es_Exonerado: Optional[bool] = None
    codigo_Constancia_Exonerado: Optional[str] = Field(default=None, max_length=50)
    codigo_Registro_SAG: Optional[str] = Field(default=None, max_length=50)

    @field_validator("genero", mode="before")
    @classmethod
    def normalizar_genero(cls, valor):
        if isinstance(valor, str):
            return valor.strip().upper()
        return valor

    @field_validator(
    "rtn",
    "primer_Nombre",
    "segundo_Nombre",
    "primer_Apellido",
    "segundo_Apellido",
    "telefono",
    "correo",
    "codigo_Constancia_Exonerado",
    "codigo_Registro_SAG",
    mode="before"
    )

    @classmethod
    def limpiar_texto(cls, valor):
        if isinstance(valor, str):
            limpio = valor.strip()
            return limpio if limpio != "" else None
        return valor

    @model_validator(mode="after")
    def validar_exoneracion_parcial(self):
        if self.es_Exonerado is True and not self.codigo_Constancia_Exonerado:
            raise ValueError(
                "si es_Exonerado es verdadero, debe indicar codigo_Constancia_Exonerado."
            )
        return self

class ClienteResponse(ClienteBase):
    model_config = ConfigDict(from_attributes=True)

    id_Cliente: int
    tipo_cliente: Optional[str] = None
    estado_cliente: Optional[str] = None
            
