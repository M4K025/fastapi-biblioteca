"""
crud/libro.py
Operaciones CRUD — encapsulan toda la lógica de acceso a base de datos.
"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
from datetime import datetime

from app.models.libro import Libro, Autor, Prestamo
from app.schemas.libro import (
    LibroCreate, LibroUpdate,
    AutorCreate, PrestamoCreate,
)


# ── AUTORES ───────────────────────────────────────────────────────────────────

def get_autor(db: Session, autor_id: int) -> Optional[Autor]:
    return db.query(Autor).filter(Autor.id == autor_id).first()


def get_autores(db: Session, skip: int = 0, limit: int = 100) -> List[Autor]:
    return db.query(Autor).offset(skip).limit(limit).all()


def create_autor(db: Session, autor: AutorCreate) -> Autor:
    db_autor = Autor(**autor.model_dump())
    db.add(db_autor)
    db.commit()
    db.refresh(db_autor)
    return db_autor


def delete_autor(db: Session, autor_id: int) -> Optional[Autor]:
    autor = db.query(Autor).filter(Autor.id == autor_id).first()
    if autor:
        db.delete(autor)
        db.commit()
    return autor


# ── LIBROS ────────────────────────────────────────────────────────────────────

def get_libro(db: Session, libro_id: int) -> Optional[Libro]:
    return db.query(Libro).filter(Libro.id == libro_id).first()


def get_libro_by_isbn(db: Session, isbn: str) -> Optional[Libro]:
    return db.query(Libro).filter(Libro.isbn == isbn).first()


def get_libros(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    disponible: Optional[bool] = None,
    genero: Optional[str] = None,
    titulo: Optional[str] = None,
) -> List[Libro]:
    query = db.query(Libro)
    if disponible is not None:
        query = query.filter(Libro.disponible == disponible)
    if genero:
        query = query.filter(Libro.genero.ilike(f"%{genero}%"))
    if titulo:
        query = query.filter(Libro.titulo.ilike(f"%{titulo}%"))
    return query.offset(skip).limit(limit).all()


def create_libro(db: Session, libro: LibroCreate) -> Libro:
    db_libro = Libro(**libro.model_dump())
    db.add(db_libro)
    db.commit()
    db.refresh(db_libro)
    return db_libro


def update_libro(db: Session, libro_id: int, datos: LibroUpdate) -> Optional[Libro]:
    libro = db.query(Libro).filter(Libro.id == libro_id).first()
    if not libro:
        return None
    for campo, valor in datos.model_dump(exclude_unset=True).items():
        setattr(libro, campo, valor)
    db.commit()
    db.refresh(libro)
    return libro


def delete_libro(db: Session, libro_id: int) -> Optional[Libro]:
    libro = db.query(Libro).filter(Libro.id == libro_id).first()
    if libro:
        db.delete(libro)
        db.commit()
    return libro


# ── PRÉSTAMOS ─────────────────────────────────────────────────────────────────

def create_prestamo(db: Session, prestamo: PrestamoCreate) -> Optional[Prestamo]:
    libro = db.query(Libro).filter(Libro.id == prestamo.libro_id).first()
    if not libro or not libro.disponible:
        return None
    db_prestamo = Prestamo(**prestamo.model_dump())
    libro.disponible = False
    db.add(db_prestamo)
    db.commit()
    db.refresh(db_prestamo)
    return db_prestamo


def devolver_libro(db: Session, prestamo_id: int) -> Optional[Prestamo]:
    prestamo = db.query(Prestamo).filter(Prestamo.id == prestamo_id).first()
    if not prestamo or prestamo.devuelto:
        return None
    prestamo.devuelto  = True
    prestamo.fecha_fin = datetime.utcnow()
    # Marcar libro como disponible de nuevo
    libro = db.query(Libro).filter(Libro.id == prestamo.libro_id).first()
    if libro:
        libro.disponible = True
    db.commit()
    db.refresh(prestamo)
    return prestamo


def get_prestamos(
    db: Session,
    activos: Optional[bool] = None,
    skip: int = 0,
    limit: int = 50,
) -> List[Prestamo]:
    query = db.query(Prestamo)
    if activos is not None:
        query = query.filter(Prestamo.devuelto == (not activos))
    return query.offset(skip).limit(limit).all()


# ── ESTADÍSTICAS ──────────────────────────────────────────────────────────────

def get_estadisticas(db: Session) -> dict:
    total_libros      = db.query(func.count(Libro.id)).scalar()
    libros_disponibles = db.query(func.count(Libro.id)).filter(Libro.disponible == True).scalar()
    total_autores     = db.query(func.count(Autor.id)).scalar()
    prestamos_activos = db.query(func.count(Prestamo.id)).filter(Prestamo.devuelto == False).scalar()
    generos = [
        r[0] for r in db.query(Libro.genero).filter(Libro.genero != None).distinct().all()
    ]
    return {
        "total_libros":      total_libros,
        "libros_disponibles": libros_disponibles,
        "total_autores":     total_autores,
        "prestamos_activos": prestamos_activos,
        "generos":           sorted(generos),
    }
