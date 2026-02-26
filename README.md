# 📚 Biblioteca Digital API — FastAPI

> API REST completa para gestión de una biblioteca digital.  
> Universidad Distrital Francisco José de Caldas — Ingeniería  
> Andrés Felipe Casilimas Bazurto · 20251020068 · Febrero 2026

---

## 🗂️ Estructura del Proyecto

```
fastapi-biblioteca/
├── app/
│   ├── main.py              # 🔑 App FastAPI + lifespan + middleware
│   ├── database.py          # SQLAlchemy engine + get_db()
│   ├── models/
│   │   └── libro.py         # Modelos ORM: Autor, Libro, Prestamo
│   ├── schemas/
│   │   └── libro.py         # Schemas Pydantic v2 con field_validator
│   ├── crud/
│   │   └── libro.py         # Operaciones CRUD (sin lógica HTTP)
│   └── routers/
│       ├── libros.py        # Endpoints /libros — con BackgroundTasks
│       ├── autores.py       # Endpoints /autores
│       └── prestamos.py     # Endpoints /prestamos
├── tests/
│   └── test_api.py          # 15 tests con TestClient
├── requirements.txt
└── README.md
```

---

## 🧠 Conceptos de FastAPI Demostrados

| Concepto | Dónde se aplica |
|---|---|
| **Path Operations** GET/POST/PATCH/DELETE | `routers/*.py` |
| **Pydantic v2** con `field_validator` | `schemas/libro.py` |
| **Dependency Injection** `Depends(get_db)` | `routers/*.py` + `main.py` |
| **SQLAlchemy ORM** (modelos + relaciones) | `models/libro.py` |
| **Separación Models/Schemas/CRUD/Routers** | Estructura completa |
| **Background Tasks** | `routers/libros.py` — notificación al crear |
| **Middleware** X-Process-Time-ms | `main.py` |
| **HTTPException** 404/409/422 | Todos los routers |
| **Exception Handler** personalizado | `main.py` |
| **CORS** habilitado | `main.py` |
| **Testing** con `TestClient` + fixtures | `tests/test_api.py` |
| **Lifespan** (startup/shutdown) | `main.py` |

---

## ▶️ Instalación y Ejecución

### 1. Clonar el repositorio
```bash
git clone https://github.com/TU_USUARIO/fastapi-biblioteca.git
cd fastapi-biblioteca
```

### 2. Crear entorno virtual e instalar dependencias
```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 3. Iniciar el servidor
```bash
uvicorn app.main:app --reload
```

La API arranca en **http://localhost:8000** y carga automáticamente datos de ejemplo (4 autores, 7 libros).

---

## 📖 Documentación Interactiva

| URL | Descripción |
|---|---|
| http://localhost:8000/docs | **Swagger UI** — prueba los endpoints directamente |
| http://localhost:8000/redoc | ReDoc — documentación de referencia |

---

## 🔌 Endpoints Disponibles

### Raíz
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Bienvenida |
| GET | `/estadisticas` | Conteos globales |

### Libros
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/libros/` | Listar con filtros (`disponible`, `genero`, `titulo`) |
| GET | `/libros/{id}` | Obtener libro por ID |
| POST | `/libros/` | Crear libro (dispara background task) |
| PATCH | `/libros/{id}` | Actualizar parcialmente |
| DELETE | `/libros/{id}` | Eliminar |

### Autores
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/autores/` | Listar autores |
| GET | `/autores/{id}` | Autor con sus libros |
| POST | `/autores/` | Crear autor |
| DELETE | `/autores/{id}` | Eliminar |

### Préstamos
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/prestamos/` | Listar préstamos (filtro `activos`) |
| POST | `/prestamos/` | Registrar préstamo (marca libro no disponible) |
| PATCH | `/prestamos/{id}/devolver` | Devolver libro |

---

## 🧪 Ejecutar Tests

```bash
pytest tests/ -v
```

Los 15 tests cubren: CRUD completo, validaciones Pydantic (precio negativo, año futuro, ISBN duplicado), ciclo completo préstamo → devolución, y casos de error.

---

## 🔗 Referencias

- [Documentación oficial FastAPI](https://fastapi.tiangolo.com)
- Ramírez, S. (2024). *FastAPI Documentation*.
- [Informe técnico completo (PDF)](./FastAPI.pdf) — Casilimas Bazurto, 2026
