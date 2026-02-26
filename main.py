"""
main.py - Punto de entrada de la API Biblioteca Digital.
"""
import time
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import engine, Base, get_db, SessionLocal
from app.routers import libros, autores, prestamos
from app.schemas.libro import EstadisticasOut
from app.crud.libro import get_estadisticas

logging.basicConfig(level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)


def _poblar_datos_ejemplo():
    from app.models.libro import Autor, Libro
    db = SessionLocal()
    try:
        if db.query(Autor).count() > 0:
            return
        autores_data = [
            Autor(nombre="Gabriel García Márquez", nacionalidad="Colombiana"),
            Autor(nombre="Jorge Luis Borges",       nacionalidad="Argentina"),
            Autor(nombre="Isabel Allende",           nacionalidad="Chilena"),
            Autor(nombre="Julio Cortázar",           nacionalidad="Argentina"),
        ]
        db.add_all(autores_data)
        db.flush()
        libros_data = [
            Libro(titulo="Cien años de soledad",            isbn="978-0-06-088328-7",
                  anio=1967, genero="Realismo mágico",       precio=32.90, autor_id=autores_data[0].id),
            Libro(titulo="El amor en los tiempos del cólera", isbn="978-0-307-38973-9",
                  anio=1985, genero="Realismo mágico",       precio=28.50, autor_id=autores_data[0].id),
            Libro(titulo="Ficciones",                       isbn="978-0-8021-3030-2",
                  anio=1944, genero="Ficción especulativa",  precio=21.00, autor_id=autores_data[1].id),
            Libro(titulo="El Aleph",                        isbn="978-0-14-028680-7",
                  anio=1949, genero="Ficción especulativa",  precio=19.50, autor_id=autores_data[1].id),
            Libro(titulo="La casa de los espíritus",        isbn="978-0-553-38380-1",
                  anio=1982, genero="Realismo mágico",       precio=27.00, autor_id=autores_data[2].id),
            Libro(titulo="Rayuela",                         isbn="978-0-394-72521-5",
                  anio=1963, genero="Novela experimental",   precio=35.00, autor_id=autores_data[3].id),
            Libro(titulo="Bestiario",                       isbn="978-84-204-8160-5",
                  anio=1951, genero="Cuentos",               precio=18.00, autor_id=autores_data[3].id),
        ]
        db.add_all(libros_data)
        db.commit()
        logger.info(f"Datos de ejemplo: {len(autores_data)} autores, {len(libros_data)} libros")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Iniciando Biblioteca Digital API...")
    Base.metadata.create_all(bind=engine)
    _poblar_datos_ejemplo()
    yield
    logger.info("API detenida.")


app = FastAPI(
    title="Biblioteca Digital API",
    description=(
        "API REST para gestión de una biblioteca.\n\n"
        "**Conceptos del informe FastAPI:** Pydantic v2, Dependency Injection, "
        "SQLAlchemy, Background Tasks, Middleware, Manejo de errores.\n\n"
        "_Andrés Felipe Casilimas Bazurto · 20251020068_"
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    response.headers["X-Process-Time-ms"] = str(round((time.time() - start) * 1000, 2))
    return response


class BibliotecaException(Exception):
    def __init__(self, mensaje: str):
        self.mensaje = mensaje


@app.exception_handler(BibliotecaException)
async def biblioteca_exception_handler(request: Request, exc: BibliotecaException):
    return JSONResponse(status_code=400, content={"error": "BibliotecaException", "detalle": exc.mensaje})


app.include_router(libros.router)
app.include_router(autores.router)
app.include_router(prestamos.router)


@app.get("/", tags=["Raíz"])
async def root():
    return {"mensaje": "Biblioteca Digital API v1.0.0", "docs": "/docs", "redoc": "/redoc"}


@app.get("/estadisticas", response_model=EstadisticasOut, tags=["Raíz"],
         summary="Estadísticas generales")
def estadisticas(db: Session = Depends(get_db)):
    return get_estadisticas(db)
