"""
routers/prestamos.py
Router de préstamos — gestiona el ciclo prestar/devolver.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.libro import PrestamoCreate, PrestamoOut, Mensaje
from app.crud import libro as crud

router = APIRouter(prefix="/prestamos", tags=["Préstamos"])


@router.get("/", response_model=List[PrestamoOut], summary="Listar préstamos")
def listar_prestamos(
    activos: Optional[bool] = Query(default=None, description="true=solo activos, false=solo devueltos"),
    skip:  int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    return crud.get_prestamos(db, activos=activos, skip=skip, limit=limit)


@router.post("/", response_model=PrestamoOut, status_code=201, summary="Registrar préstamo")
def registrar_prestamo(prestamo: PrestamoCreate, db: Session = Depends(get_db)):
    """
    Registra que un usuario toma prestado un libro.
    El libro queda marcado como **no disponible**.
    Retorna 409 si el libro no existe o ya está prestado.
    """
    nuevo = crud.create_prestamo(db, prestamo)
    if not nuevo:
        raise HTTPException(
            status_code=409,
            detail="El libro no existe o ya está prestado"
        )
    return nuevo


@router.patch("/{prestamo_id}/devolver", response_model=PrestamoOut, summary="Devolver libro")
def devolver_libro(prestamo_id: int, db: Session = Depends(get_db)):
    """
    Marca el préstamo como devuelto y el libro vuelve a estar **disponible**.
    """
    prestamo = crud.devolver_libro(db, prestamo_id)
    if not prestamo:
        raise HTTPException(
            status_code=404,
            detail="Préstamo no encontrado o ya fue devuelto"
        )
    return prestamo
