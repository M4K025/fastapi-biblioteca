"""
tests/test_api.py
Tests con TestClient de FastAPI.
Cubre: GET, POST, PATCH, DELETE, validaciones Pydantic, préstamos.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db

# ── BD en memoria para tests ──────────────────────────────────────────────────
TEST_DB_URL = "sqlite:///./test_biblioteca.db"
engine_test  = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSession  = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine_test)
    yield
    Base.metadata.drop_all(bind=engine_test)


client = TestClient(app)


# ══════════════════════════════════════════════════════════════════════════════
# AUTORES
# ══════════════════════════════════════════════════════════════════════════════

def test_crear_autor():
    r = client.post("/autores/", json={"nombre": "Andrés Casilimas", "nacionalidad": "Colombiana"})
    assert r.status_code == 201
    data = r.json()
    assert data["nombre"] == "Andrés Casilimas"
    assert data["id"] == 1


def test_listar_autores_vacio():
    r = client.get("/autores/")
    assert r.status_code == 200
    assert r.json() == []


def test_obtener_autor_no_existente():
    r = client.get("/autores/999")
    assert r.status_code == 404


def test_autor_nombre_muy_corto():
    r = client.post("/autores/", json={"nombre": "A"})
    assert r.status_code == 422  # Validación Pydantic


# ══════════════════════════════════════════════════════════════════════════════
# LIBROS
# ══════════════════════════════════════════════════════════════════════════════

def _crear_autor_y_libro():
    autor = client.post("/autores/", json={"nombre": "Test Autor"}).json()
    libro = client.post("/libros/", json={
        "titulo": "Mi Libro de Prueba",
        "isbn":   "123-456-789",
        "anio":   2024,
        "genero": "Prueba",
        "precio": 15.99,
        "autor_id": autor["id"],
    }).json()
    return autor, libro


def test_crear_libro():
    _, libro = _crear_autor_y_libro()
    assert libro["titulo"] == "Mi Libro de Prueba"
    assert libro["disponible"] is True
    assert libro["precio"] == 15.99


def test_isbn_duplicado():
    _crear_autor_y_libro()
    r = client.post("/libros/", json={"titulo": "Otro", "isbn": "123-456-789", "precio": 10.0})
    assert r.status_code == 409


def test_precio_negativo_rechazado():
    r = client.post("/libros/", json={"titulo": "Libro inválido", "precio": -5.0})
    assert r.status_code == 422


def test_anio_futuro_rechazado():
    r = client.post("/libros/", json={"titulo": "Libro futuro", "anio": 2099})
    assert r.status_code == 422


def test_actualizar_libro_parcial():
    _, libro = _crear_autor_y_libro()
    r = client.patch(f"/libros/{libro['id']}", json={"precio": 99.99, "disponible": False})
    assert r.status_code == 200
    assert r.json()["precio"] == 99.99
    assert r.json()["disponible"] is False


def test_eliminar_libro():
    _, libro = _crear_autor_y_libro()
    r = client.delete(f"/libros/{libro['id']}")
    assert r.status_code == 200
    # Verificar que ya no existe
    assert client.get(f"/libros/{libro['id']}").status_code == 404


def test_filtrar_libros_por_disponibilidad():
    _crear_autor_y_libro()
    r = client.get("/libros/?disponible=true")
    assert r.status_code == 200
    assert all(l["disponible"] for l in r.json())


# ══════════════════════════════════════════════════════════════════════════════
# PRÉSTAMOS
# ══════════════════════════════════════════════════════════════════════════════

def test_ciclo_completo_prestamo_devolucion():
    _, libro = _crear_autor_y_libro()

    # Prestar
    r = client.post("/prestamos/", json={"libro_id": libro["id"], "usuario": "Carlos R."})
    assert r.status_code == 201
    prestamo_id = r.json()["id"]

    # Verificar que el libro ya no está disponible
    libro_actualizado = client.get(f"/libros/{libro['id']}").json()
    assert libro_actualizado["disponible"] is False

    # No se puede prestar dos veces
    r2 = client.post("/prestamos/", json={"libro_id": libro["id"], "usuario": "Otro"})
    assert r2.status_code == 409

    # Devolver
    r3 = client.patch(f"/prestamos/{prestamo_id}/devolver")
    assert r3.status_code == 200
    assert r3.json()["devuelto"] is True

    # Ahora el libro vuelve a estar disponible
    assert client.get(f"/libros/{libro['id']}").json()["disponible"] is True


def test_devolucion_duplicada():
    _, libro = _crear_autor_y_libro()
    prestamo = client.post("/prestamos/", json={"libro_id": libro["id"], "usuario": "Test"}).json()
    client.patch(f"/prestamos/{prestamo['id']}/devolver")
    r = client.patch(f"/prestamos/{prestamo['id']}/devolver")
    assert r.status_code == 404


# ══════════════════════════════════════════════════════════════════════════════
# ESTADÍSTICAS
# ══════════════════════════════════════════════════════════════════════════════

def test_estadisticas():
    _crear_autor_y_libro()
    r = client.get("/estadisticas")
    assert r.status_code == 200
    data = r.json()
    assert data["total_libros"] >= 1
    assert data["total_autores"] >= 1
    assert "generos" in data
