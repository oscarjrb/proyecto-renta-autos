from datetime import date
from typing import Optional
from pydantic import BaseModel


class ReporteFiltros(BaseModel):
    fecha_inicio: date
    fecha_fin: date
    categoria: Optional[str] = None