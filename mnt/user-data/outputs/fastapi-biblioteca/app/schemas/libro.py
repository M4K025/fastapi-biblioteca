"""
schemas/libro.py
Schemas Pydantic — validación de entrada/salida de la API.
Separados intencionalmente de los modelos SQLAlchemy.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime


# ── AUTOR ─────────────────────────────────────────────────────────────────────

class AutorBase(BaseModel):
    nombre:       str = Field(min_length=2, max_length=100, examples=["Gabriel García Márquez"])
    nacionalidad: Optional[str] = Field(default=None, max_length=60)
    activo:       bool = True


class AutorCreate(AutorBase):
    pass


class AutorOut(AutorBase):
    id: int

    model_config = {"from_attributes": True}


class AutorConLibros(AutorOut):
    libros: List["LibroOut"] = []

    model_config = {"from_attributes": True}


# ── LIBRO ─────────────────────────────────────────────────────────────────────

class LibroBase(BaseModel):
    titulo:    str   = Field(min_length=1, max_length=200, examples=["Cien años de soledad"])
    isbn:      Optional[str] = Field(default=None, max_length=20)
    anio:      Optional[int] = Field(default=None, ge=1000, le=2100)
    genero:    Optional[str] = Field(default=None, max_length=60)
    precio:    Optional[float] = Field(default=None, gt=0)
    disponible: bool = True
    autor_id:  Optional[int] = None

    @field_validator("isbn")
    @classmethod
    def isbn_formato(cls, v):
        if v and not v.replace("-", "").replace(" ", "").isdigit():
            raise ValueError("ISBN debe contener solo dígitos y guiones")
        return v

    @field_validator("anio")
    @classmethod
    def anio_valido(cls, v):
        if v and v > datetime.now().year:
            raise ValueError(f"El año no puede ser mayor a {datetime.now().year}")
        return v


class LibroCreate(LibroBase):
    pass


class LibroUpdate(BaseModel):
    titulo:     Optional[str]   = Field(default=None, min_length=1, max_length=200)
    precio:     Optional[float] = Field(default=None, gt=0)
    disponible: Optional[bool]  = None
    genero:     Optional[str]   = None


class LibroOut(LibroBase):
    id:         int
    created_at: datetime
    autor:      Optional[AutorOut] = None

    model_config = {"from_attributes": True}


# ── PRÉSTAMO ──────────────────────────────────────────────────────────────────

class PrestamoCreate(BaseModel):
    libro_id: int
    usuario:  str = Field(min_length=3, max_length=100, examples=["Andrés Casilimas"])


class PrestamoOut(BaseModel):
    id:           int
    libro_id:     int
    usuario:      str
    fecha_inicio: datetime
    fecha_fin:    Optional[datetime]
    devuelto:     bool
    libro:        Optional[LibroOut] = None

    model_config = {"from_attributes": True}


# ── RESPUESTAS GENÉRICAS ──────────────────────────────────────────────────────

class Mensaje(BaseModel):
    mensaje: str
    detalle: Optional[str] = None


class EstadisticasOut(BaseModel):
    total_libros:     int
    libros_disponibles: int
    total_autores:    int
    prestamos_activos: int
    generos:          List[str]


# Actualizar forward references
AutorConLibros.model_rebuild()
