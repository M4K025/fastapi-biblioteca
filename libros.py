"""
routers/libros.py
Router de libros — define todos los endpoints del recurso /libros.
"""

import logging
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.libro import LibroCreate, LibroUpdate, LibroOut, Mensaje
from app.crud import libro as crud

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/libros", tags=["Libros"])


# ── Tarea de fondo: simula notificación por email ─────────────────────────────

def notificar_nuevo_libro(titulo: str):
    """Background task: en producción enviaría un email/notificación."""
    logger.info(f"[BG] Nuevo libro registrado: '{titulo}' — notificación enviada.")


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/", response_model=List[LibroOut], summary="Listar libros")
def listar_libros(
    skip:       int            = Query(default=0, ge=0),
    limit:      int            = Query(default=20, ge=1, le=100),
    disponible: Optional[bool] = Query(default=None, description="Filtrar por disponibilidad"),
    genero:     Optional[str]  = Query(default=None, description="Filtrar por género"),
    titulo:     Optional[str]  = Query(default=None, description="Buscar por título"),
    db: Session = Depends(get_db),
):
    """
    Retorna la lista de libros con filtros opcionales.

    - **disponible**: `true` = solo disponibles, `false` = solo prestados
    - **genero**: búsqueda parcial insensible a mayúsculas
    - **titulo**: búsqueda parcial insensible a mayúsculas
    """
    libros = crud.get_libros(db, skip=skip, limit=limit,
                              disponible=disponible, genero=genero, titulo=titulo)
    logger.info(f"GET /libros → {len(libros)} resultados")
    return libros


@router.get("/{libro_id}", response_model=LibroOut, summary="Obtener libro por ID")
def obtener_libro(libro_id: int, db: Session = Depends(get_db)):
    libro = crud.get_libro(db, libro_id)
    if not libro:
        raise HTTPException(status_code=404, detail=f"Libro {libro_id} no encontrado")
    return libro


@router.post("/", response_model=LibroOut, status_code=201, summary="Crear libro")
def crear_libro(
    libro: LibroCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Crea un nuevo libro. Si se proporciona ISBN, debe ser único.
    Dispara una **background task** de notificación al finalizar.
    """
    if libro.isbn and crud.get_libro_by_isbn(db, libro.isbn):
        raise HTTPException(status_code=409, detail=f"Ya existe un libro con ISBN {libro.isbn}")
    nuevo = crud.create_libro(db, libro)
    background_tasks.add_task(notificar_nuevo_libro, nuevo.titulo)
    logger.info(f"POST /libros → creado ID={nuevo.id}")
    return nuevo


@router.patch("/{libro_id}", response_model=LibroOut, summary="Actualizar libro parcialmente")
def actualizar_libro(libro_id: int, datos: LibroUpdate, db: Session = Depends(get_db)):
    """
    Actualización **parcial** (PATCH): solo los campos enviados se modifican.
    """
    libro = crud.update_libro(db, libro_id, datos)
    if not libro:
        raise HTTPException(status_code=404, detail=f"Libro {libro_id} no encontrado")
    return libro


@router.delete("/{libro_id}", response_model=Mensaje, summary="Eliminar libro")
def eliminar_libro(libro_id: int, db: Session = Depends(get_db)):
    libro = crud.delete_libro(db, libro_id)
    if not libro:
        raise HTTPException(status_code=404, detail=f"Libro {libro_id} no encontrado")
    return Mensaje(mensaje="Libro eliminado", detalle=libro.titulo)
