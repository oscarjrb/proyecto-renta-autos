from datetime import date
from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator, model_validator

CAMPOS_TEXTO = (
    "rtn",
    "primer_Nombre",
    "segundo_Nombre",
    "primer_Apellido",
    "segundo_Apellido",
    "telefono",
    "correo",
    "codigo_Constancia_Exonerado",
    "codigo_Registro_SAG",
)


def _limpiar_texto(valor):
    if isinstance(valor, str):
        limpio = valor.strip()
        return limpio if limpio != "" else None
    return valor


def _normalizar_genero(valor):
    if isinstance(valor, str):
        return valor.strip().upper()
    return valor


def _validar_exoneracion(es_exonerado, codigo):
    if es_exonerado is True and not codigo:
        raise ValueError("si es_Exonerado es verdadero, debe indicar codigo_Constancia_Exonerado.")


class LicenciaDatos(BaseModel):
    numero_Licencia: str = Field(..., min_length=3, max_length=50)
    fecha_Vencimiento: date
    categorias: list[int] = Field(..., min_length=1)

    @field_validator("numero_Licencia", mode="before")
    @classmethod
    def limpiar_numero(cls, valor):
        return valor.strip().upper() if isinstance(valor, str) else valor

    @field_validator("categorias")
    @classmethod
    def sin_repetidas(cls, valor):
        return sorted(set(valor))


class TarjetaNueva(BaseModel):
    # Se recibe el numero completo, pero solo se guardan solo los ultimos 4 digitos
    id_Banco: int = Field(..., gt=0)
    id_Marca_Tarjeta: int = Field(..., gt=0)
    id_Tipo_Tarjeta: int = Field(..., gt=0)
    numero_Tarjeta: str
    es_Principal: bool = True

    @field_validator("numero_Tarjeta", mode="before")
    @classmethod
    def solo_digitos(cls, valor):
        digitos = "".join(ch for ch in str(valor or "") if ch.isdigit())
        if not 13 <= len(digitos) <= 19:
            raise ValueError("el número de tarjeta debe tener entre 13 y 19 dígitos.")
        return digitos


class ClienteCreate(BaseModel):
    id_Usuario: Optional[int] = Field(default=None, gt=0)
    id_Tipo_Cliente: int = Field(..., gt=0)
    id_Estado_Cliente: int = Field(..., gt=0)
    rtn: str = Field(..., min_length=1, max_length=14)
    primer_Nombre: str = Field(..., min_length=1, max_length=100)
    segundo_Nombre: Optional[str] = Field(default=None, max_length=100)
    primer_Apellido: str = Field(..., min_length=1, max_length=100)
    segundo_Apellido: Optional[str] = Field(default=None, max_length=100)
    genero: Literal["F", "M"]
    telefono: str = Field(..., min_length=1, max_length=30)
    correo: str = Field(..., min_length=1, max_length=150)
    es_Exonerado: bool = False
    codigo_Constancia_Exonerado: Optional[str] = Field(default=None, max_length=50)
    codigo_Registro_SAG: Optional[str] = Field(default=None, max_length=50)
    licencia: Optional[LicenciaDatos] = None
    tarjeta: Optional[TarjetaNueva] = None

    @field_validator("genero", mode="before")
    @classmethod
    def normalizar_genero(cls, valor):
        return _normalizar_genero(valor)

    @field_validator(*CAMPOS_TEXTO, mode="before")
    @classmethod
    def limpiar_texto(cls, valor):
        return _limpiar_texto(valor)

    @model_validator(mode="after")
    def validar_exoneracion(self):
        _validar_exoneracion(self.es_Exonerado, self.codigo_Constancia_Exonerado)
        return self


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
    licencia: Optional[LicenciaDatos] = None
    tarjeta: Optional[TarjetaNueva] = None

    @field_validator("genero", mode="before")
    @classmethod
    def normalizar_genero(cls, valor):
        return _normalizar_genero(valor)

    @field_validator(*CAMPOS_TEXTO, mode="before")
    @classmethod
    def limpiar_texto(cls, valor):
        return _limpiar_texto(valor)

    @model_validator(mode="after")
    def validar_exoneracion_parcial(self):
        _validar_exoneracion(self.es_Exonerado, self.codigo_Constancia_Exonerado)
        return self