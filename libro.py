"""
models/libro.py
Modelos SQLAlchemy — definen la estructura de la base de datos.
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class Autor(Base):
    __tablename__ = "autores"

    id          = Column(Integer, primary_key=True, index=True)
    nombre      = Column(String(100), nullable=False)
    nacionalidad = Column(String(60))
    activo      = Column(Boolean, default=True)

    libros = relationship("Libro", back_populates="autor")


class Libro(Base):
    __tablename__ = "libros"

    id           = Column(Integer, primary_key=True, index=True)
    titulo       = Column(String(200), nullable=False, index=True)
    isbn         = Column(String(20), unique=True, index=True)
    anio         = Column(Integer)
    genero       = Column(String(60))
    precio       = Column(Float)
    disponible   = Column(Boolean, default=True)
    created_at   = Column(DateTime, default=datetime.utcnow)
    autor_id     = Column(Integer, ForeignKey("autores.id"))

    autor     = relationship("Autor", back_populates="libros")
    prestamos = relationship("Prestamo", back_populates="libro")


class Prestamo(Base):
    __tablename__ = "prestamos"

    id           = Column(Integer, primary_key=True, index=True)
    libro_id     = Column(Integer, ForeignKey("libros.id"))
    usuario      = Column(String(100), nullable=False)
    fecha_inicio = Column(DateTime, default=datetime.utcnow)
    fecha_fin    = Column(DateTime, nullable=True)
    devuelto     = Column(Boolean, default=False)

    libro = relationship("Libro", back_populates="prestamos")
