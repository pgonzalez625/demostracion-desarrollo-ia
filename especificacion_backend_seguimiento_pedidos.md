# Especificación funcional y arquitectura backend

Proyecto: Gestor de seguimiento de pedidos  
Stack: Python 3.12, FastAPI, PostgreSQL, SQLAlchemy 2.0, Alembic, Pydantic, JWT, Passlib bcrypt, Uvicorn, Pydantic Settings, Pytest, Ruff

## 1. Objetivo del documento

Este documento define el backlog funcional y la arquitectura base para construir una API backend modular de seguimiento de pedidos.

El resultado está pensado para que un desarrollador o un agente de IA implemente el proyecto por etapas, con separación clara entre rutas, esquemas, modelos, servicios, repositorios, configuración y pruebas.

## 2. Alcance funcional

La aplicación permite:

1. Registrar usuarios.
2. Iniciar sesión con correo y contraseña.
3. Emitir access tokens JWT.
4. Consultar el usuario autenticado.
5. Administrar productos.
6. Crear pedidos asociados a usuarios.
7. Consultar pedidos según rol.
8. Consultar pedidos por id.
9. Actualizar estados de pedidos.
10. Cancelar pedidos y restaurar stock.
11. Aplicar autorización por rol.
12. Validar reglas de negocio desde servicios.

## 3. Roles del sistema

| Rol | Descripción |
|---|---|
| admin | Usuario con permisos administrativos sobre productos, usuarios y pedidos. |
| cliente | Usuario final que crea y consulta sus propios pedidos. |

## 4. Estados principales

### 4.1 Estados de usuario

| Estado | Descripción |
|---|---|
| activo | Usuario habilitado para autenticarse y operar. |
| inactivo | Usuario bloqueado para autenticarse u operar. |

### 4.2 Estados de producto

| Estado | Descripción |
|---|---|
| activo | Producto disponible para consulta y compra. |
| inactivo | Producto oculto para compra, pero conservado por trazabilidad. |

### 4.3 Estados de pedido

| Estado | Descripción |
|---|---|
| pendiente | Pedido creado y pendiente de confirmación. |
| confirmado | Pedido confirmado por administración. |
| en_preparacion | Pedido en proceso operativo. |
| enviado | Pedido despachado. |
| entregado | Pedido finalizado. |
| cancelado | Pedido anulado. |

## 5. Historias de usuario

### HU-001. Inicializar proyecto backend

| Campo | Detalle |
|---|---|
| Título | Inicializar proyecto backend |
| Descripción | Como desarrollador, necesito una base de proyecto FastAPI con configuración inicial, dependencias, estructura modular y herramientas de calidad. |
| Rol involucrado | Desarrollador |
| Objetivo funcional | Crear la base técnica del proyecto sin implementar casos de negocio. |
| Prioridad | Alta |
| Dependencias | Ninguna |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un repositorio vacío | Cuando se inicializa el proyecto | Entonces existe una estructura base para app, tests, alembic y configuración. |
| Dado el proyecto configurado | Cuando se ejecuta Ruff | Entonces el análisis termina sin errores. |
| Dado el proyecto configurado | Cuando se ejecuta Pytest | Entonces existe una prueba mínima de salud que pasa. |
| Dado el entorno local | Cuando se inicia Uvicorn | Entonces la API responde en el endpoint de health check. |

### HU-002. Configurar base de datos y migraciones

| Campo | Detalle |
|---|---|
| Título | Configurar PostgreSQL, SQLAlchemy y Alembic |
| Descripción | Como desarrollador, necesito conectar la aplicación a PostgreSQL y gestionar cambios de esquema con Alembic. |
| Rol involucrado | Desarrollador |
| Objetivo funcional | Tener persistencia relacional versionada. |
| Prioridad | Alta |
| Dependencias | HU-001 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dada una variable DATABASE_URL válida | Cuando inicia la aplicación | Entonces se crea una sesión de base de datos inyectable. |
| Dado un modelo SQLAlchemy nuevo | Cuando se genera una migración | Entonces Alembic detecta los cambios del modelo. |
| Dada una base de datos vacía | Cuando se ejecutan migraciones | Entonces se crean las tablas requeridas. |
| Dada una conexión fallida | Cuando inicia una operación de base de datos | Entonces se retorna un error controlado o se registra el fallo. |

### HU-003. Registrar usuario cliente

| Campo | Detalle |
|---|---|
| Título | Registrar usuario cliente |
| Descripción | Como cliente, necesito crear una cuenta con nombre, correo y contraseña. |
| Rol involucrado | cliente |
| Objetivo funcional | Permitir el alta de usuarios clientes con contraseña segura. |
| Prioridad | Alta |
| Dependencias | HU-002 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un correo no registrado | Cuando envío nombre, correo y contraseña válidos | Entonces se crea un usuario con rol cliente. |
| Dada una contraseña válida | Cuando se guarda el usuario | Entonces la contraseña queda almacenada como hash bcrypt. |
| Dado un correo ya registrado | Cuando intento registrar otro usuario con ese correo | Entonces recibo error 409. |
| Dado un payload inválido | Cuando intento registrar el usuario | Entonces recibo error 422 con detalle de validación. |

### HU-004. Iniciar sesión con JWT

| Campo | Detalle |
|---|---|
| Título | Iniciar sesión |
| Descripción | Como usuario, necesito autenticarme con correo y contraseña para recibir un access token JWT. |
| Rol involucrado | admin, cliente |
| Objetivo funcional | Emitir tokens válidos para endpoints privados. |
| Prioridad | Alta |
| Dependencias | HU-003 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un usuario activo | Cuando envío correo y contraseña correctos | Entonces recibo access_token y token_type bearer. |
| Dado un usuario inexistente | Cuando intento iniciar sesión | Entonces recibo error 401. |
| Dado un usuario inactivo | Cuando intento iniciar sesión | Entonces recibo error 403. |
| Dada una contraseña incorrecta | Cuando intento iniciar sesión | Entonces recibo error 401. |
| Dado un token emitido | Cuando se valida su firma y expiración | Entonces se obtiene el identificador del usuario. |

### HU-005. Consultar usuario autenticado

| Campo | Detalle |
|---|---|
| Título | Consultar perfil autenticado |
| Descripción | Como usuario autenticado, necesito consultar mi información básica. |
| Rol involucrado | admin, cliente |
| Objetivo funcional | Exponer el usuario asociado al token actual. |
| Prioridad | Alta |
| Dependencias | HU-004 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un token válido | Cuando consulto `/auth/me` | Entonces recibo id, nombre, correo, rol y estado. |
| Dado un token expirado | Cuando consulto `/auth/me` | Entonces recibo error 401. |
| Dado un token mal formado | Cuando consulto `/auth/me` | Entonces recibo error 401. |
| Dado un usuario inactivo | Cuando consulta un endpoint privado | Entonces recibo error 403. |

### HU-006. Consultar usuarios como administrador

| Campo | Detalle |
|---|---|
| Título | Consultar usuarios |
| Descripción | Como admin, necesito consultar usuarios registrados para administrar el sistema. |
| Rol involucrado | admin |
| Objetivo funcional | Habilitar consulta administrativa de usuarios. |
| Prioridad | Media |
| Dependencias | HU-005 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un usuario admin autenticado | Cuando consulta `/users` | Entonces recibe una lista paginada de usuarios. |
| Dado un usuario cliente autenticado | Cuando consulta `/users` | Entonces recibe error 403. |
| Dado un id de usuario existente | Cuando el admin consulta `/users/{id}` | Entonces recibe la información del usuario. |
| Dado un id inexistente | Cuando el admin consulta `/users/{id}` | Entonces recibe error 404. |

### HU-007. Crear producto como administrador

| Campo | Detalle |
|---|---|
| Título | Crear producto |
| Descripción | Como admin, necesito registrar productos con nombre, descripción, precio, stock y estado. |
| Rol involucrado | admin |
| Objetivo funcional | Crear el catálogo de productos disponible para pedidos. |
| Prioridad | Alta |
| Dependencias | HU-005 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un admin autenticado | Cuando envía datos válidos de producto | Entonces se crea el producto activo por defecto. |
| Dado un cliente autenticado | Cuando intenta crear un producto | Entonces recibe error 403. |
| Dado un precio menor o igual a cero | Cuando intenta crear el producto | Entonces recibe error 422. |
| Dado un stock menor a cero | Cuando intenta crear el producto | Entonces recibe error 422. |

### HU-008. Consultar productos

| Campo | Detalle |
|---|---|
| Título | Consultar productos |
| Descripción | Como usuario, necesito consultar productos disponibles. |
| Rol involucrado | admin, cliente, usuario no autenticado si se decide catálogo público |
| Objetivo funcional | Exponer el catálogo de productos activos. |
| Prioridad | Alta |
| Dependencias | HU-007 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado que existen productos activos | Cuando consulto `/products` | Entonces recibo una lista paginada. |
| Dado un producto activo existente | Cuando consulto `/products/{id}` | Entonces recibo su detalle. |
| Dado un producto inexistente | Cuando consulto `/products/{id}` | Entonces recibo error 404. |
| Dado un producto inactivo | Cuando un cliente lo consulta por id | Entonces recibe error 404 o estado no disponible según regla elegida. |
| Dado un admin autenticado | Cuando consulta productos | Entonces también identifica productos inactivos si se habilita filtro administrativo. |

### HU-009. Actualizar producto como administrador

| Campo | Detalle |
|---|---|
| Título | Actualizar producto |
| Descripción | Como admin, necesito modificar datos de un producto existente. |
| Rol involucrado | admin |
| Objetivo funcional | Mantener actualizado el catálogo. |
| Prioridad | Alta |
| Dependencias | HU-007 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un producto existente | Cuando el admin envía datos válidos | Entonces el producto se actualiza. |
| Dado un cliente autenticado | Cuando intenta actualizar un producto | Entonces recibe error 403. |
| Dado un producto inexistente | Cuando el admin intenta actualizarlo | Entonces recibe error 404. |
| Dado un precio inválido | Cuando el admin actualiza el producto | Entonces recibe error 422. |
| Dado un stock inválido | Cuando el admin actualiza el producto | Entonces recibe error 422. |

### HU-010. Eliminar o desactivar producto

| Campo | Detalle |
|---|---|
| Título | Eliminar o desactivar producto |
| Descripción | Como admin, necesito eliminar productos sin pedidos asociados o marcarlos como inactivos cuando ya tienen trazabilidad en pedidos. |
| Rol involucrado | admin |
| Objetivo funcional | Conservar consistencia histórica de pedidos. |
| Prioridad | Alta |
| Dependencias | HU-007 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un producto sin pedidos asociados | Cuando el admin lo elimina | Entonces el producto se elimina físicamente o se marca inactivo según estrategia elegida. |
| Dado un producto asociado a pedidos | Cuando el admin intenta eliminarlo | Entonces el producto se marca como inactivo. |
| Dado un cliente autenticado | Cuando intenta eliminar un producto | Entonces recibe error 403. |
| Dado un producto inexistente | Cuando el admin intenta eliminarlo | Entonces recibe error 404. |
| Dado un producto inactivo | Cuando un cliente crea un pedido | Entonces no se permite usar ese producto. |

### HU-011. Crear pedido como cliente

| Campo | Detalle |
|---|---|
| Título | Crear pedido |
| Descripción | Como cliente, necesito crear un pedido con uno o varios productos activos. |
| Rol involucrado | cliente |
| Objetivo funcional | Registrar pedidos, calcular totales y descontar stock. |
| Prioridad | Alta |
| Dependencias | HU-005, HU-008 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un cliente autenticado | Cuando envía una lista de productos y cantidades válidas | Entonces se crea un pedido en estado pendiente. |
| Dado un pedido sin productos | Cuando intenta crearlo | Entonces recibe error 422. |
| Dado un producto inactivo | Cuando intenta incluirlo en el pedido | Entonces recibe error 400. |
| Dado un producto inexistente | Cuando intenta incluirlo en el pedido | Entonces recibe error 404. |
| Dada una cantidad mayor al stock | Cuando intenta crear el pedido | Entonces recibe error 409. |
| Dado un pedido válido | Cuando se crea | Entonces se descuentan las cantidades del stock. |
| Dado un pedido válido | Cuando se crea | Entonces se calcula subtotal por ítem y total del pedido. |
| Dado un fallo durante la creación | Cuando se ejecuta la transacción | Entonces no se descuenta stock parcialmente. |

### HU-012. Consultar pedidos propios

| Campo | Detalle |
|---|---|
| Título | Consultar pedidos propios |
| Descripción | Como cliente, necesito consultar mis pedidos. |
| Rol involucrado | cliente |
| Objetivo funcional | Permitir seguimiento personal de pedidos. |
| Prioridad | Alta |
| Dependencias | HU-011 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un cliente autenticado | Cuando consulta `/orders` | Entonces recibe sus propios pedidos. |
| Dado un cliente con varios pedidos | Cuando consulta `/orders` | Entonces recibe resultados paginados. |
| Dado un cliente sin pedidos | Cuando consulta `/orders` | Entonces recibe una lista vacía. |
| Dado un cliente autenticado | Cuando consulta pedidos de otro usuario | Entonces no recibe esos registros. |

### HU-013. Consultar todos los pedidos como administrador

| Campo | Detalle |
|---|---|
| Título | Consultar todos los pedidos |
| Descripción | Como admin, necesito consultar todos los pedidos del sistema. |
| Rol involucrado | admin |
| Objetivo funcional | Dar visibilidad operativa al administrador. |
| Prioridad | Alta |
| Dependencias | HU-011 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un admin autenticado | Cuando consulta `/orders` | Entonces recibe pedidos de todos los usuarios. |
| Dado un cliente autenticado | Cuando consulta `/orders` | Entonces recibe únicamente sus propios pedidos. |
| Dado un admin autenticado | Cuando filtra por estado | Entonces recibe pedidos que cumplen el filtro. |
| Dado un admin autenticado | Cuando filtra por usuario_id | Entonces recibe pedidos del usuario indicado. |

### HU-014. Consultar pedido por id

| Campo | Detalle |
|---|---|
| Título | Consultar pedido por id |
| Descripción | Como usuario autenticado, necesito consultar el detalle de un pedido según mis permisos. |
| Rol involucrado | admin, cliente |
| Objetivo funcional | Exponer pedido con ítems, productos, cantidades, subtotales y total. |
| Prioridad | Alta |
| Dependencias | HU-011 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un admin autenticado | Cuando consulta cualquier pedido por id | Entonces recibe el detalle completo. |
| Dado un cliente autenticado | Cuando consulta un pedido propio | Entonces recibe el detalle completo. |
| Dado un cliente autenticado | Cuando consulta un pedido ajeno | Entonces recibe error 404 o 403 según criterio de seguridad. |
| Dado un id inexistente | Cuando se consulta el pedido | Entonces recibe error 404. |

### HU-015. Actualizar estado de pedido como administrador

| Campo | Detalle |
|---|---|
| Título | Actualizar estado de pedido |
| Descripción | Como admin, necesito cambiar el estado de un pedido para reflejar su avance operativo. |
| Rol involucrado | admin |
| Objetivo funcional | Gestionar el ciclo de vida del pedido. |
| Prioridad | Alta |
| Dependencias | HU-011, HU-014 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un admin autenticado | Cuando envía un estado válido | Entonces el pedido cambia de estado. |
| Dado un cliente autenticado | Cuando intenta cambiar el estado | Entonces recibe error 403. |
| Dado un estado inválido | Cuando se intenta actualizar | Entonces recibe error 422. |
| Dado un pedido cancelado | Cuando se intenta cambiar a otro estado | Entonces recibe error 409. |
| Dado un pedido entregado | Cuando se intenta cancelar | Entonces recibe error 409. |

### HU-016. Cancelar pedido y restaurar stock

| Campo | Detalle |
|---|---|
| Título | Cancelar pedido |
| Descripción | Como cliente o admin, necesito cancelar un pedido permitido y restaurar el stock descontado. |
| Rol involucrado | admin, cliente |
| Objetivo funcional | Anular pedidos bajo reglas controladas. |
| Prioridad | Alta |
| Dependencias | HU-011, HU-014 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado un cliente autenticado | Cuando cancela un pedido propio en estado pendiente | Entonces el pedido queda cancelado. |
| Dado un admin autenticado | Cuando cancela un pedido permitido | Entonces el pedido queda cancelado. |
| Dado un pedido cancelado | Cuando se cancela otra vez | Entonces recibe error 409. |
| Dado un pedido entregado | Cuando se intenta cancelar | Entonces recibe error 409. |
| Dado un pedido cancelado correctamente | Cuando termina la operación | Entonces se restaura el stock de cada producto. |
| Dado un fallo durante la cancelación | Cuando se ejecuta la transacción | Entonces no se restaura stock parcialmente. |

### HU-017. Manejar errores de dominio

| Campo | Detalle |
|---|---|
| Título | Manejar errores de negocio y validación |
| Descripción | Como consumidor de la API, necesito recibir respuestas claras y consistentes ante errores. |
| Rol involucrado | admin, cliente, desarrollador |
| Objetivo funcional | Estandarizar errores HTTP y errores de dominio. |
| Prioridad | Alta |
| Dependencias | HU-001 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dada una entidad inexistente | Cuando se consulta por id | Entonces se retorna 404 con código de error consistente. |
| Dada una operación no permitida | Cuando se ejecuta | Entonces se retorna 403. |
| Dada una regla de negocio violada | Cuando se ejecuta la operación | Entonces se retorna 400 o 409 según el caso. |
| Dado un payload inválido | Cuando llega al endpoint | Entonces se retorna 422. |
| Dado un error inesperado | Cuando ocurre | Entonces se registra el error y se retorna 500 genérico. |

### HU-018. Implementar pruebas automatizadas

| Campo | Detalle |
|---|---|
| Título | Implementar pruebas automatizadas |
| Descripción | Como desarrollador, necesito pruebas para validar servicios, repositorios, autenticación, autorización y endpoints. |
| Rol involucrado | Desarrollador |
| Objetivo funcional | Aumentar confianza en cambios futuros. |
| Prioridad | Alta |
| Dependencias | HU-003 a HU-017 |

Criterios de aceptación:

| Given | When | Then |
|---|---|---|
| Dado el proyecto implementado | Cuando se ejecuta Pytest | Entonces las pruebas pasan. |
| Dada la lógica de pedidos | Cuando se prueba creación con stock válido | Entonces el stock se descuenta. |
| Dada la lógica de cancelación | Cuando se cancela un pedido | Entonces el stock se restaura. |
| Dado un cliente | Cuando intenta crear productos | Entonces la prueba valida error 403. |
| Dado un token inválido | Cuando se consulta endpoint privado | Entonces la prueba valida error 401. |
| Dado Ruff configurado | Cuando se ejecuta el análisis | Entonces no se reportan errores de estilo. |

## 6. Arquitectura recomendada

### 6.1 Estilo arquitectónico

Se recomienda una arquitectura modular por capas, centrada en casos de uso.

Separación propuesta:

1. Routers: entrada HTTP, validación superficial y dependencias.
2. Schemas: contratos Pydantic de entrada y salida.
3. Services: reglas de negocio y coordinación transaccional.
4. Repositories: acceso a datos con SQLAlchemy.
5. Models: entidades ORM.
6. Core: configuración, seguridad, errores y utilidades comunes.
7. DB: sesión, base declarativa y configuración de persistencia.
8. Tests: pruebas de endpoints, servicios y repositorios.

Regla principal: la lógica de negocio vive en servicios, no en routers.

## 7. Estructura de carpetas sugerida

```text
order-tracking-api/
  app/
    __init__.py
    main.py

    api/
      __init__.py
      deps.py
      v1/
        __init__.py
        router.py
        endpoints/
          __init__.py
          auth.py
          users.py
          products.py
          orders.py

    core/
      __init__.py
      config.py
      security.py
      errors.py
      enums.py

    db/
      __init__.py
      base.py
      session.py

    models/
      __init__.py
      user.py
      product.py
      order.py
      order_item.py

    schemas/
      __init__.py
      auth.py
      user.py
      product.py
      order.py
      error.py

    repositories/
      __init__.py
      user_repository.py
      product_repository.py
      order_repository.py

    services/
      __init__.py
      auth_service.py
      user_service.py
      product_service.py
      order_service.py

  alembic/
    versions/
    env.py

  tests/
    conftest.py
    test_health.py
    api/
      test_auth.py
      test_products.py
      test_orders.py
    services/
      test_order_service.py

  .env.example
  alembic.ini
  pyproject.toml
  README.md
```

## 8. Responsabilidad de cada módulo

| Módulo | Responsabilidad |
|---|---|
| `app/main.py` | Crear instancia FastAPI, registrar routers, middleware y handlers de errores. |
| `api/deps.py` | Definir dependencias reutilizables: sesión DB, usuario actual, validación de admin. |
| `api/v1/router.py` | Agrupar routers versionados bajo `/api/v1`. |
| `api/v1/endpoints/auth.py` | Exponer registro, login y usuario autenticado. |
| `api/v1/endpoints/users.py` | Exponer consulta administrativa de usuarios. |
| `api/v1/endpoints/products.py` | Exponer CRUD de productos. |
| `api/v1/endpoints/orders.py` | Exponer creación, consulta, estado y cancelación de pedidos. |
| `core/config.py` | Cargar variables de entorno con Pydantic Settings. |
| `core/security.py` | Hash de contraseñas, verificación bcrypt, creación y validación JWT. |
| `core/errors.py` | Excepciones de dominio y handlers HTTP. |
| `core/enums.py` | Enumeraciones de rol, estado de pedido y estados activos. |
| `db/session.py` | Crear engine, sessionmaker y dependencia de sesión. |
| `db/base.py` | Base declarativa y carga de modelos para Alembic. |
| `models/` | Definir tablas y relaciones SQLAlchemy. |
| `schemas/` | Definir contratos Pydantic de request y response. |
| `repositories/` | Encapsular queries y operaciones de persistencia. |
| `services/` | Implementar reglas de negocio y transacciones. |
| `tests/` | Validar comportamiento funcional, reglas de negocio y permisos. |

## 9. Configuración recomendada

Variables de entorno mínimas:

```env
APP_NAME=Order Tracking API
APP_ENV=local
DEBUG=true
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/order_tracking
JWT_SECRET_KEY=change-me
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
BCRYPT_ROUNDS=12
```

Recomendaciones:

1. No versionar `.env`.
2. Mantener `.env.example` como contrato de configuración.
3. Usar `pydantic-settings` para centralizar lectura de variables.
4. Validar valores requeridos al iniciar la aplicación.
5. Separar configuración local, test y producción mediante variables.

## 10. Modelos principales de base de datos

### 10.1 User

Tabla: `users`

| Campo | Tipo sugerido | Reglas |
|---|---|---|
| id | UUID o Integer | Primary key. |
| name | String | Requerido. |
| email | String | Requerido, único, indexado. |
| password_hash | String | Requerido. |
| role | Enum | admin o cliente. |
| is_active | Boolean | Default true. |
| created_at | DateTime timezone | Default now. |
| updated_at | DateTime timezone | Actualizado en cambios. |

Relaciones:

1. Un usuario tiene muchos pedidos.
2. Un pedido pertenece a un usuario.

### 10.2 Product

Tabla: `products`

| Campo | Tipo sugerido | Reglas |
|---|---|---|
| id | UUID o Integer | Primary key. |
| name | String | Requerido. |
| description | Text | Opcional. |
| price | Numeric(12, 2) | Mayor que cero. |
| stock | Integer | Mayor o igual a cero. |
| is_active | Boolean | Default true. |
| created_at | DateTime timezone | Default now. |
| updated_at | DateTime timezone | Actualizado en cambios. |

Relaciones:

1. Un producto tiene muchos detalles de pedido.
2. Si existen detalles asociados, no se elimina físicamente.

### 10.3 Order

Tabla: `orders`

| Campo | Tipo sugerido | Reglas |
|---|---|---|
| id | UUID o Integer | Primary key. |
| user_id | FK users.id | Requerido. |
| status | Enum | Estado del pedido. |
| total | Numeric(12, 2) | Mayor o igual a cero. |
| created_at | DateTime timezone | Default now. |
| updated_at | DateTime timezone | Actualizado en cambios. |

Relaciones:

1. Un pedido pertenece a un usuario.
2. Un pedido tiene muchos ítems.

### 10.4 OrderItem

Tabla: `order_items`

| Campo | Tipo sugerido | Reglas |
|---|---|---|
| id | UUID o Integer | Primary key. |
| order_id | FK orders.id | Requerido. |
| product_id | FK products.id | Requerido. |
| quantity | Integer | Mayor que cero. |
| unit_price | Numeric(12, 2) | Precio congelado al crear el pedido. |
| subtotal | Numeric(12, 2) | quantity multiplicado por unit_price. |

Relaciones:

1. Un ítem pertenece a un pedido.
2. Un ítem referencia un producto.

## 11. Relaciones entre entidades

```text
User 1 ---- N Order
Order 1 ---- N OrderItem
Product 1 ---- N OrderItem
```

Reglas de integridad:

1. `users.email` debe ser único.
2. `orders.user_id` referencia `users.id`.
3. `order_items.order_id` referencia `orders.id`.
4. `order_items.product_id` referencia `products.id`.
5. `products.stock` no debe ser negativo.
6. `order_items.quantity` debe ser mayor que cero.
7. `products.price`, `orders.total`, `order_items.unit_price` y `order_items.subtotal` deben ser valores no negativos.
8. El precio del pedido debe guardarse en `order_items.unit_price` para preservar trazabilidad histórica.

## 12. Endpoints REST recomendados

Base path: `/api/v1`

### 12.1 Health

| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| GET | `/health` | Público | Verificar estado básico de la API. |

### 12.2 Autenticación

| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| POST | `/auth/register` | Público | Registrar usuario cliente. |
| POST | `/auth/login` | Público | Iniciar sesión y obtener token JWT. |
| GET | `/auth/me` | Autenticado | Obtener usuario actual. |

Payload sugerido para registro:

```json
{
  "name": "Pablo Gonzalez",
  "email": "pablo@example.com",
  "password": "StrongPassword123"
}
```

Payload sugerido para login:

```json
{
  "email": "pablo@example.com",
  "password": "StrongPassword123"
}
```

Respuesta sugerida de login:

```json
{
  "access_token": "jwt-token",
  "token_type": "bearer"
}
```

### 12.3 Usuarios

| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| GET | `/users` | admin | Listar usuarios. |
| GET | `/users/{user_id}` | admin | Consultar usuario por id. |

### 12.4 Productos

| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| POST | `/products` | admin | Crear producto. |
| GET | `/products` | Público o autenticado | Listar productos. |
| GET | `/products/{product_id}` | Público o autenticado | Consultar producto por id. |
| PUT | `/products/{product_id}` | admin | Actualizar producto completo. |
| PATCH | `/products/{product_id}` | admin | Actualizar producto parcial. |
| DELETE | `/products/{product_id}` | admin | Eliminar o desactivar producto. |

Payload sugerido para crear producto:

```json
{
  "name": "Teclado mecánico",
  "description": "Teclado compacto con switches brown",
  "price": 180000,
  "stock": 25,
  "is_active": true
}
```

### 12.5 Pedidos

| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| POST | `/orders` | cliente | Crear pedido. |
| GET | `/orders` | admin, cliente | Listar pedidos según rol. |
| GET | `/orders/{order_id}` | admin, dueño del pedido | Consultar pedido por id. |
| PATCH | `/orders/{order_id}/status` | admin | Actualizar estado del pedido. |
| POST | `/orders/{order_id}/cancel` | admin, dueño del pedido con reglas | Cancelar pedido y restaurar stock. |

Payload sugerido para crear pedido:

```json
{
  "items": [
    {
      "product_id": 1,
      "quantity": 2
    },
    {
      "product_id": 3,
      "quantity": 1
    }
  ]
}
```

Respuesta sugerida de pedido:

```json
{
  "id": 10,
  "user_id": 5,
  "status": "pendiente",
  "total": 540000,
  "items": [
    {
      "id": 1,
      "product_id": 1,
      "quantity": 2,
      "unit_price": 180000,
      "subtotal": 360000
    },
    {
      "id": 2,
      "product_id": 3,
      "quantity": 1,
      "unit_price": 180000,
      "subtotal": 180000
    }
  ],
  "created_at": "2026-06-30T20:00:00-05:00",
  "updated_at": "2026-06-30T20:00:00-05:00"
}
```

## 13. Flujo de autenticación

1. El usuario se registra mediante `/auth/register`.
2. La contraseña se valida con Pydantic.
3. La contraseña se convierte a hash mediante Passlib bcrypt.
4. El usuario se guarda con rol `cliente` y estado activo.
5. El usuario inicia sesión mediante `/auth/login`.
6. El servicio de autenticación busca el usuario por correo.
7. El servicio verifica contraseña con bcrypt.
8. El servicio valida que el usuario esté activo.
9. El servicio crea un JWT con `sub`, `role`, `iat` y `exp`.
10. El cliente envía el token en el header `Authorization: Bearer <token>`.
11. La dependencia `get_current_user` valida el token, carga el usuario y verifica estado activo.

Claims recomendados:

```json
{
  "sub": "user-id",
  "role": "cliente",
  "iat": 1782867600,
  "exp": 1782871200
}
```

## 14. Estrategia de autorización por roles

Dependencias sugeridas:

1. `get_db`: entrega una sesión SQLAlchemy.
2. `get_current_user`: valida token y retorna usuario autenticado.
3. `require_active_user`: bloquea usuarios inactivos.
4. `require_admin`: permite acceso a usuarios con rol admin.
5. `require_order_owner_or_admin`: valida propiedad del pedido o rol admin.

Reglas por caso:

| Recurso | Acción | Rol permitido |
|---|---|---|
| Usuarios | Registrar cliente | Público |
| Usuarios | Consultar usuarios | admin |
| Auth | Login | Público |
| Auth | Consultar perfil | admin, cliente |
| Productos | Crear | admin |
| Productos | Consultar | Público o autenticado |
| Productos | Actualizar | admin |
| Productos | Eliminar o desactivar | admin |
| Pedidos | Crear | cliente |
| Pedidos | Consultar propios | cliente |
| Pedidos | Consultar todos | admin |
| Pedidos | Consultar por id | admin, dueño |
| Pedidos | Cambiar estado | admin |
| Pedidos | Cancelar | admin, dueño con reglas |

Regla recomendada: las dependencias validan acceso general, pero las reglas de propiedad se refuerzan en el servicio.

## 15. Estrategia de manejo de errores

Formato recomendado:

```json
{
  "error": {
    "code": "INSUFFICIENT_STOCK",
    "message": "No hay stock suficiente para el producto solicitado.",
    "details": {
      "product_id": 1,
      "requested_quantity": 5,
      "available_stock": 2
    }
  }
}
```

Errores sugeridos:

| Código HTTP | Código interno | Caso |
|---|---|---|
| 400 | INVALID_ORDER | Pedido sin ítems o datos de negocio inválidos. |
| 401 | INVALID_CREDENTIALS | Credenciales incorrectas o token inválido. |
| 401 | TOKEN_EXPIRED | Token expirado. |
| 403 | FORBIDDEN | Rol insuficiente. |
| 403 | USER_INACTIVE | Usuario inactivo. |
| 404 | USER_NOT_FOUND | Usuario inexistente. |
| 404 | PRODUCT_NOT_FOUND | Producto inexistente. |
| 404 | ORDER_NOT_FOUND | Pedido inexistente o inaccesible. |
| 409 | EMAIL_ALREADY_REGISTERED | Correo ya registrado. |
| 409 | INSUFFICIENT_STOCK | Stock insuficiente. |
| 409 | INVALID_ORDER_STATUS_TRANSITION | Cambio de estado no permitido. |
| 409 | ORDER_ALREADY_CANCELLED | Pedido ya cancelado. |
| 422 | VALIDATION_ERROR | Error de validación Pydantic. |
| 500 | INTERNAL_ERROR | Error inesperado. |

Excepciones de dominio sugeridas:

1. `DomainError`
2. `NotFoundError`
3. `ConflictError`
4. `ForbiddenError`
5. `UnauthorizedError`
6. `InvalidOperationError`
7. `InsufficientStockError`

## 16. Reglas de negocio detalladas

### 16.1 Creación de pedido

Flujo recomendado:

1. Validar usuario autenticado.
2. Validar que el usuario tenga rol cliente.
3. Validar que el pedido tenga al menos un ítem.
4. Consolidar productos repetidos en el payload.
5. Consultar productos por id.
6. Validar que todos existan.
7. Validar que todos estén activos.
8. Validar stock suficiente por producto.
9. Calcular subtotal por ítem con el precio actual del producto.
10. Calcular total del pedido.
11. Crear pedido en estado `pendiente`.
12. Crear ítems con `unit_price` congelado.
13. Descontar stock.
14. Confirmar transacción.

### 16.2 Cancelación de pedido

Flujo recomendado:

1. Cargar pedido con ítems.
2. Validar permisos: admin o dueño del pedido.
3. Validar que el pedido no esté cancelado.
4. Validar que el pedido no esté entregado.
5. Cambiar estado a `cancelado`.
6. Restaurar stock por cada ítem.
7. Confirmar transacción.

### 16.3 Eliminación de producto

Flujo recomendado:

1. Validar rol admin.
2. Cargar producto.
3. Revisar si tiene ítems de pedido asociados.
4. Si no tiene asociaciones, eliminar físicamente o marcar inactivo según decisión técnica.
5. Si tiene asociaciones, marcar `is_active = false`.
6. Nunca borrar datos necesarios para reconstruir pedidos históricos.

Recomendación: usar borrado lógico para productos desde el inicio. Esto simplifica trazabilidad y evita ramas de comportamiento.

## 17. Transacciones

Operaciones que deben ejecutarse de forma atómica:

1. Crear pedido y descontar stock.
2. Cancelar pedido y restaurar stock.
3. Actualizar estado de pedido.
4. Eliminar o desactivar producto.

Recomendación técnica:

1. Abrir transacción desde el servicio.
2. Evitar commits dentro de repositorios.
3. Repositorios agregan, actualizan y consultan.
4. Servicio controla commit y rollback.
5. Usar bloqueo de filas o estrategia equivalente si se quiere evitar sobreventa en escenarios concurrentes.

Para stock en concurrencia, usar una de estas opciones:

1. `SELECT FOR UPDATE` sobre productos involucrados.
2. Update condicional: descontar stock si `stock >= quantity`.
3. Nivel de aislamiento adecuado para el caso de prueba.

Para este proyecto demostrativo, `SELECT FOR UPDATE` en productos del pedido es una buena opción.

## 18. Esquemas Pydantic recomendados

### 18.1 User

1. `UserCreate`
2. `UserRead`
3. `UserAdminRead`

Campos de entrada:

```json
{
  "name": "string",
  "email": "user@example.com",
  "password": "string"
}
```

Campos de salida:

```json
{
  "id": 1,
  "name": "string",
  "email": "user@example.com",
  "role": "cliente",
  "is_active": true,
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### 18.2 Auth

1. `LoginRequest`
2. `TokenResponse`
3. `CurrentUserResponse`

### 18.3 Product

1. `ProductCreate`
2. `ProductUpdate`
3. `ProductRead`
4. `ProductListResponse`

### 18.4 Order

1. `OrderCreate`
2. `OrderItemCreate`
3. `OrderRead`
4. `OrderItemRead`
5. `OrderStatusUpdate`
6. `OrderListResponse`

## 19. Repositorios sugeridos

### 19.1 UserRepository

Métodos:

1. `get_by_id(user_id)`
2. `get_by_email(email)`
3. `list(skip, limit)`
4. `create(user)`
5. `exists_by_email(email)`

### 19.2 ProductRepository

Métodos:

1. `get_by_id(product_id)`
2. `list(skip, limit, include_inactive)`
3. `create(product)`
4. `update(product, data)`
5. `soft_delete(product)`
6. `has_order_items(product_id)`
7. `get_many_for_update(product_ids)`

### 19.3 OrderRepository

Métodos:

1. `get_by_id(order_id)`
2. `get_by_id_with_items(order_id)`
3. `list_for_user(user_id, skip, limit)`
4. `list_all(skip, limit, status, user_id)`
5. `create(order)`
6. `update_status(order, status)`
7. `add_items(order, items)`

## 20. Servicios sugeridos

### 20.1 AuthService

Responsabilidades:

1. Registrar usuarios clientes.
2. Verificar credenciales.
3. Crear access tokens.
4. Resolver usuario autenticado.

### 20.2 UserService

Responsabilidades:

1. Consultar usuarios.
2. Validar acceso administrativo.

### 20.3 ProductService

Responsabilidades:

1. Crear productos.
2. Actualizar productos.
3. Consultar catálogo.
4. Desactivar productos.
5. Aplicar regla de no eliminar productos con pedidos.

### 20.4 OrderService

Responsabilidades:

1. Crear pedidos.
2. Validar productos activos.
3. Validar stock.
4. Calcular subtotales y total.
5. Descontar stock.
6. Consultar pedidos por rol.
7. Consultar pedido por id con validación de propiedad.
8. Cambiar estado.
9. Cancelar pedido.
10. Restaurar stock.

## 21. Estrategia de pruebas

### 21.1 Pruebas unitarias

Cubrir servicios y reglas de negocio:

1. Registro con correo duplicado.
2. Login con credenciales válidas.
3. Login con usuario inactivo.
4. Creación de pedido con stock suficiente.
5. Creación de pedido con stock insuficiente.
6. Creación de pedido con producto inactivo.
7. Cancelación de pedido y restauración de stock.
8. Cambio de estado por admin.
9. Bloqueo de cambio de estado por cliente.
10. Desactivación de producto con pedidos asociados.

### 21.2 Pruebas de integración

Cubrir endpoints con base de datos de prueba:

1. `POST /auth/register`
2. `POST /auth/login`
3. `GET /auth/me`
4. `POST /products` como admin.
5. `POST /products` como cliente, error 403.
6. `GET /products`
7. `POST /orders`
8. `GET /orders` como cliente.
9. `GET /orders` como admin.
10. `PATCH /orders/{id}/status`
11. `POST /orders/{id}/cancel`

### 21.3 Base de datos de pruebas

Opciones recomendadas:

1. PostgreSQL en Docker o Testcontainers.
2. Base de datos dedicada `order_tracking_test`.
3. Migraciones aplicadas antes de la suite.
4. Limpieza por transacción o truncado entre pruebas.

Para una demo simple, usar Docker Compose con PostgreSQL local y una base de datos de test separada.

### 21.4 Fixtures sugeridas

1. `db_session`
2. `client`
3. `admin_user`
4. `customer_user`
5. `admin_token`
6. `customer_token`
7. `active_product`
8. `inactive_product`
9. `order_factory`

## 22. Calidad de código

Configuración recomendada en `pyproject.toml`:

1. Ruff para lint y formato.
2. Pytest para pruebas.
3. Coverage opcional.
4. Separar dependencias de desarrollo.
5. Scripts de ejecución para lint, format, test y run.

Comandos sugeridos:

```bash
ruff check .
ruff format .
pytest
uvicorn app.main:app --reload
alembic upgrade head
alembic revision --autogenerate -m "create initial tables"
```

## 23. Orden recomendado de implementación

| Orden | Entrega | Historias |
|---|---|---|
| 1 | Base técnica del proyecto | HU-001 |
| 2 | Persistencia y migraciones | HU-002 |
| 3 | Usuarios y registro | HU-003 |
| 4 | Autenticación JWT | HU-004, HU-005 |
| 5 | Autorización por roles | HU-006, base para HU-007 a HU-016 |
| 6 | CRUD de productos | HU-007, HU-008, HU-009, HU-010 |
| 7 | Creación de pedidos | HU-011 |
| 8 | Consulta de pedidos | HU-012, HU-013, HU-014 |
| 9 | Gestión de estado y cancelación | HU-015, HU-016 |
| 10 | Errores homogéneos | HU-017 |
| 11 | Pruebas y calidad | HU-018 |

## 24. Recomendación para desarrollo asistido por IA

Dividir el trabajo en ramas pequeñas:

1. `feature/project-bootstrap`
2. `feature/database-alembic`
3. `feature/users-registration`
4. `feature/auth-jwt`
5. `feature/products-crud`
6. `feature/orders-create`
7. `feature/orders-query`
8. `feature/orders-status-cancel`
9. `feature/error-handling`
10. `feature/tests-quality`

Para cada rama:

1. Implementar una historia o grupo pequeño de historias.
2. Ejecutar Ruff.
3. Ejecutar Pytest.
4. Crear migración si hay cambios de modelos.
5. Actualizar README si cambia la forma de ejecutar.
6. Crear pull request con evidencia de pruebas.

## 25. Definición de terminado

Una historia se considera terminada cuando:

1. El endpoint o servicio está implementado.
2. Las reglas de negocio asociadas están cubiertas.
3. Existen pruebas relevantes.
4. Ruff no reporta errores.
5. Las migraciones aplican correctamente.
6. La documentación mínima está actualizada.
7. Los errores HTTP son consistentes.
8. No existe lógica de negocio dentro de routers.
9. Las dependencias de FastAPI se usan para sesión, autenticación y autorización.
10. Los datos sensibles no aparecen en respuestas de la API.

## 26. Decisiones técnicas recomendadas

| Tema | Decisión recomendada |
|---|---|
| Identificadores | UUID si se quiere una API menos predecible, Integer si se prioriza simplicidad. |
| Producto eliminado | Borrado lógico mediante `is_active = false`. |
| Precio en pedidos | Congelar precio en `order_items.unit_price`. |
| Total del pedido | Guardar total calculado para trazabilidad. |
| Contraseña | Guardar únicamente hash bcrypt. |
| Token | JWT con access token y expiración configurable. |
| Refresh token | Fuera del alcance inicial. |
| Roles | Enum persistido como string. |
| Estados de pedido | Enum persistido como string. |
| Paginación | `skip` y `limit` para demo, cursor para casos avanzados. |
| Concurrencia de stock | `SELECT FOR UPDATE` en creación y cancelación de pedidos. |
| Productos públicos | Catálogo consultable sin token o con token según decisión del equipo. Para demo, público simplifica pruebas. |

## 27. Primer alcance mínimo viable

Para una primera versión demostrable, implementar:

1. Health check.
2. Registro de cliente.
3. Login JWT.
4. Usuario autenticado.
5. Crear producto como admin.
6. Listar productos activos.
7. Crear pedido como cliente.
8. Consultar pedidos propios.
9. Consultar todos los pedidos como admin.
10. Cancelar pedido.
11. Pruebas de autenticación, productos y pedidos.

Este alcance muestra autenticación, autorización, persistencia, reglas de negocio, transacciones y modularidad.
