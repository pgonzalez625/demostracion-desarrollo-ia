# Pedidos Backend

API REST para gestión y seguimiento de pedidos, construida con **FastAPI**, **SQLAlchemy 2.0** y **PostgreSQL**.

Este repositorio contiene la base técnica del proyecto. Las funcionalidades de negocio (usuarios, productos, pedidos, autenticación JWT) se implementarán en tareas posteriores.

## Requisitos

- Python 3.12 o superior
- Docker y Docker Compose (para PostgreSQL local)

## Estructura del proyecto

```
app/
├── main.py                 # Punto de entrada FastAPI
├── core/                   # Configuración, seguridad y excepciones
├── db/                     # Engine, sesión y base declarativa
├── api/v1/                 # Routers y endpoints versionados
├── models/                 # Modelos SQLAlchemy (pendiente)
├── schemas/                # Esquemas Pydantic (pendiente)
├── services/               # Lógica de negocio (pendiente)
├── repositories/           # Acceso a datos (pendiente)
└── dependencies/           # Dependencias FastAPI
tests/                      # Pruebas con Pytest
alembic/                    # Migraciones de base de datos
```

## Instalación

### 1. Clonar y entrar al proyecto

```bash
cd demostraciones-curso-ai
```

### 2. Crear entorno virtual e instalar dependencias

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 3. Configurar variables de entorno

```bash
cp .env.example .env
```

Edita `.env` si necesitas cambiar credenciales o la URL de la base de datos.

## Base de datos

### Levantar PostgreSQL con Docker Compose

```bash
docker compose up -d
```

Verifica que el contenedor esté saludable:

```bash
docker compose ps
```

### Ejecutar migraciones

Con PostgreSQL en ejecución:

```bash
alembic upgrade head
```

> No hay migraciones de tablas de negocio todavía. Alembic queda configurado para generarlas cuando se definan los modelos.

## Ejecutar la API

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

La documentación interactiva estará disponible en:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Health check

```bash
curl http://localhost:8000/api/v1/health
```

Respuesta esperada:

```json
{"status": "ok"}
```

## Pruebas

```bash
pytest
```

## Linting y formato

Verificar el código:

```bash
ruff check app tests alembic
```

Aplicar formato automático:

```bash
ruff format app tests alembic
```

## Variables de entorno

| Variable | Descripción | Valor por defecto |
|---|---|---|
| `APP_NAME` | Nombre de la aplicación | `Pedidos API` |
| `DEBUG` | Modo debug | `false` |
| `API_V1_PREFIX` | Prefijo de la API v1 | `/api/v1` |
| `DATABASE_URL` | URL de conexión PostgreSQL | `postgresql+psycopg2://postgres:postgres@localhost:5432/pedidos_db` |
| `SECRET_KEY` | Clave para JWT (uso futuro) | — |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Expiración del token (uso futuro) | `30` |
| `ALGORITHM` | Algoritmo JWT (uso futuro) | `HS256` |

## Próximos pasos

- Definir modelos SQLAlchemy (usuarios, productos, pedidos)
- Generar migraciones con Alembic
- Implementar autenticación JWT
- Desarrollar endpoints CRUD y reglas de negocio
