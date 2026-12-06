import re
from typing import Literal, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
from app.features.modulo3.schemas import LicenciaDatos, TarjetaNueva


class LoginRequest(BaseModel):
    identificador: str = Field(..., min_length=3, max_length=150)
    password: str = Field(..., min_length=4, max_length=128)


class ClienteRegistroRequest(BaseModel):
    rtn: str = Field(..., min_length=13, max_length=14)
    primer_Nombre: str = Field(..., min_length=1, max_length=100)
    segundo_Nombre: str | None = Field(default=None, max_length=100)
    primer_Apellido: str = Field(..., min_length=1, max_length=100)
    segundo_Apellido: str | None = Field(default=None, max_length=100)
    genero: str = Field(..., min_length=1, max_length=1)
    telefono: str = Field(..., min_length=6, max_length=30)
    correo: EmailStr
    password: str = Field(..., min_length=6, max_length=128)

    @field_validator("rtn")
    @classmethod
    def validar_rtn(cls, v: str) -> str:
        # Quita guiones y espacios
        limpio = re.sub(r"[^0-9A-Za-z]", "", v)
        if not limpio:
            raise ValueError("El RTN es obligatorio")
        return limpio

    @field_validator("genero")
    @classmethod
    def validar_genero(cls, v: str) -> str:
        val = v.strip().upper()
        if val not in ("F", "M"):
            raise ValueError("El género debe ser 'F' o 'M'")
        return val

    @field_validator("primer_Nombre", "primer_Apellido", "telefono", mode="before")
    @classmethod
    def quitar_espacios(cls, v):
        return v.strip() if isinstance(v, str) else v

    @field_validator("segundo_Nombre", "segundo_Apellido", mode="before")
    @classmethod
    def vacio_a_none(cls, v):
        # Un campo opcional vacio se guarda como NULL
        if isinstance(v, str):
            return v.strip() or None
        return v


class PerfilUpdate(BaseModel):
    # Datos que el usuario puede cambiar desde "Mi perfil"
    # RTN, tipo y estado lo cambia el personal en el modulo de clientes
    primer_Nombre: str = Field(..., min_length=2, max_length=100)
    segundo_Nombre: Optional[str] = Field(default=None, max_length=100)
    primer_Apellido: str = Field(..., min_length=2, max_length=100)
    segundo_Apellido: Optional[str] = Field(default=None, max_length=100)
    genero: Literal["F", "M"]
    telefono: str = Field(..., min_length=8, max_length=30)
    correo: EmailStr
    licencia: Optional[LicenciaDatos] = None  # Solo clientes
    tarjeta: Optional[TarjetaNueva] = None  # Solo clientes
    password_actual: Optional[str] = None
    password_nueva: Optional[str] = Field(default=None, min_length=6, max_length=128)

    @field_validator("primer_Nombre", "primer_Apellido", "telefono", mode="before")
    @classmethod
    def quitar_espacios(cls, v):
        return v.strip() if isinstance(v, str) else v

    @field_validator("segundo_Nombre", "segundo_Apellido", "password_actual", "password_nueva", mode="before")
    @classmethod
    def vacio_a_none(cls, v):
        if isinstance(v, str):
            return v.strip() or None
        return v

    @field_validator("genero", mode="before")
    @classmethod
    def genero_mayuscula(cls, v):
        return v.strip().upper() if isinstance(v, str) else v