"""
routers/autores.py
Router de autores.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.libro import AutorCreate, AutorOut, AutorConLibros, Mensaje
from app.crud import libro as crud

router = APIRouter(prefix="/autores", tags=["Autores"])


@router.get("/", response_model=List[AutorOut], summary="Listar autores")
def listar_autores(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return crud.get_autores(db, skip=skip, limit=limit)


@router.get("/{autor_id}", response_model=AutorConLibros, summary="Autor con sus libros")
def obtener_autor(autor_id: int, db: Session = Depends(get_db)):
    autor = crud.get_autor(db, autor_id)
    if not autor:
        raise HTTPException(status_code=404, detail=f"Autor {autor_id} no encontrado")
    return autor


@router.post("/", response_model=AutorOut, status_code=201, summary="Crear autor")
def crear_autor(autor: AutorCreate, db: Session = Depends(get_db)):
    return crud.create_autor(db, autor)


@router.delete("/{autor_id}", response_model=Mensaje, summary="Eliminar autor")
def eliminar_autor(autor_id: int, db: Session = Depends(get_db)):
    autor = crud.delete_autor(db, autor_id)
    if not autor:
        raise HTTPException(status_code=404, detail=f"Autor {autor_id} no encontrado")
    return Mensaje(mensaje="Autor eliminado", detalle=autor.nombre)
