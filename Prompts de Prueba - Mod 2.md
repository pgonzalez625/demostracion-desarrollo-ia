## 1. Asistentes Conversacionales

```
Actúa como arquitecto de software y analista funcional senior.

Quiero construir una aplicación pequeña de backend para gestionar el seguimiento de pedidos. La aplicación debe estar desarrollada en Python con FastAPI.

Contexto de la aplicación:

La aplicación será un gestor de seguimiento de pedidos. Debe permitir administrar usuarios, productos, pedidos y autenticación. El objetivo es tener una API backend clara, modular y mantenible, pensada como proyecto de demostración para desarrollo asistido por inteligencia artificial.

Stack tecnológico requerido:

Lenguaje: Python 3.12 o superior.  
Framework backend: FastAPI.  
Base de datos: PostgreSQL.  
ORM: SQLAlchemy 2.0.  
Migraciones: Alembic.  
Validación de datos: Pydantic.  
Autenticación: JWT con access token.  
Hash de contraseñas: Passlib con bcrypt.  
Servidor ASGI: Uvicorn.  
Gestión de configuración: Pydantic Settings.  
Pruebas: Pytest.  
Formato y calidad de código: Ruff.

Módulos principales de la aplicación:

1. Usuarios
    

La aplicación debe permitir registrar usuarios, consultar usuarios y manejar roles básicos.

Campos sugeridos para usuario:  
id.  
nombre.  
correo electrónico.  
contraseña en formato hash.  
rol.  
estado activo o inactivo.  
fecha de creación.  
fecha de actualización.

Roles sugeridos:  
admin.  
cliente.

2. Autenticación
    

La aplicación debe permitir iniciar sesión con correo y contraseña.  
Debe generar un token JWT válido.  
Debe proteger endpoints privados.  
Debe permitir obtener la información del usuario autenticado.

3. Productos
    

La aplicación debe permitir crear, consultar, actualizar y eliminar productos.

Campos sugeridos para producto:  
id.  
nombre.  
descripción.  
precio.  
stock disponible.  
estado activo o inactivo.  
fecha de creación.  
fecha de actualización.

4. Pedidos
    

La aplicación debe permitir crear pedidos asociados a un usuario.  
Cada pedido debe contener uno o varios productos.  
Debe calcular el total del pedido.  
Debe manejar estados del pedido.

Estados sugeridos:  
pendiente.  
confirmado.  
en preparación.  
enviado.  
entregado.  
cancelado.

Campos sugeridos para pedido:  
id.  
usuario_id.  
estado.  
total.  
fecha de creación.  
fecha de actualización.

Campos sugeridos para detalle de pedido:  
id.  
pedido_id.  
producto_id.  
cantidad.  
precio unitario.  
subtotal.

Alcance funcional:

La aplicación debe incluir endpoints REST para:  
registro de usuarios.  
inicio de sesión.  
consulta del usuario autenticado.  
CRUD de productos.  
creación de pedidos.  
consulta de pedidos.  
consulta de pedido por id.  
actualización del estado de un pedido.  
cancelación de pedido.

Reglas de negocio iniciales:

Un usuario cliente debe crear pedidos con productos activos.  
Un pedido debe tener al menos un producto.  
No se debe permitir crear pedidos con cantidades mayores al stock disponible.  
Al crear un pedido, se debe descontar el stock de los productos.  
Al cancelar un pedido, se debe restaurar el stock.  
Un usuario cliente debe consultar sus propios pedidos.  
Un usuario admin debe consultar todos los pedidos.  
Solo un usuario admin debe crear, actualizar o eliminar productos.  
Solo un usuario admin debe cambiar el estado de un pedido.  
No se debe permitir eliminar productos asociados a pedidos existentes. En ese caso, el producto debe marcarse como inactivo.

Restricciones técnicas:

La arquitectura debe ser modular.  
Debe separar rutas, esquemas, modelos, servicios, repositorios y configuración.  
Debe aplicar inyección de dependencias de FastAPI.  
Debe incluir manejo de errores con respuestas claras.  
Debe usar variables de entorno para configuración.  
Debe estar preparada para pruebas automatizadas.  
Debe evitar lógica de negocio dentro de los routers.

Tu tarea:

Genera las historias de usuario necesarias para desarrollar esta aplicación.

Para cada historia de usuario, incluye:  
título.  
descripción.  
rol involucrado.  
objetivo funcional.  
criterios de aceptación en formato Given, When, Then.  
prioridad.  
dependencias con otras historias.

Luego, propone una arquitectura recomendada para el backend.

La arquitectura debe incluir:  
estructura de carpetas sugerida.  
responsabilidad de cada módulo.  
modelos principales de base de datos.  
relaciones entre entidades.  
endpoints REST recomendados.  
flujo de autenticación.  
estrategia de autorización por roles.  
estrategia de manejo de errores.  
estrategia de pruebas.  
orden recomendado de implementación.

Entrega la respuesta de forma clara y organizada, pensada para que luego otro agente de IA o desarrollador use ese resultado como base para construir el proyecto. Dame la salida como un archivo markdown descargable.
```

## 2. IDE Copilots / Agents

```
Actúa como desarrollador backend senior especializado en Python, FastAPI y arquitectura modular.

Necesito inicializar un proyecto backend en Python con FastAPI para una aplicación de seguimiento de pedidos.

Importante:  
No implementes todavía las historias de usuario.  
No implementes lógica de negocio completa.  
No crees endpoints funcionales de usuarios, productos, pedidos ni autenticación más allá de una ruta básica de health check.  
Tu tarea es preparar la base técnica del proyecto para que luego otro agente o desarrollador implemente las funcionalidades.

Contexto del proyecto:

La aplicación será un gestor de seguimiento de pedidos. Debe administrar usuarios, productos, pedidos y autenticación. El backend será una API REST construida con FastAPI.

Stack tecnológico requerido:

Python 3.12 o superior.  
FastAPI.  
Uvicorn.  
PostgreSQL.  
SQLAlchemy 2.0.  
Alembic.  
Pydantic.  
Pydantic Settings.  
Passlib con bcrypt.  
Python JWT.  
Pytest.  
HTTPX para pruebas.  
Ruff para formato y linting.  
Python dotenv, si aplica.  
Docker y Docker Compose para levantar PostgreSQL.

Objetivo de esta tarea:

Inicializa el proyecto y deja lista la base técnica, incluyendo:

1. Configuración del entorno del proyecto.
2. Archivo de dependencias.
3. Configuración básica de FastAPI.
4. Estructura modular de carpetas.
5. Configuración centralizada con variables de entorno.
6. Conexión base a la base de datos.
7. Configuración inicial de SQLAlchemy.
8. Configuración inicial de Alembic.
9. Configuración de Docker Compose para PostgreSQL.
10. Configuración de pruebas con Pytest.
11. Configuración de Ruff.
12. Ruta health check para validar que la API responde.
13. README inicial con instrucciones para ejecutar el proyecto.
    

Estructura de carpetas sugerida:

app/  
main.py  
core/  
config.py  
security.py  
exceptions.py  
db/  
session.py  
base.py  
api/  
v1/  
router.py  
endpoints/  
health.py  
models/  
**init**.py  
schemas/  
**init**.py  
services/  
**init**.py  
repositories/  
**init**.py  
dependencies/  
**init**.py  
tests/  
conftest.py  
test_health.py  
alembic/  
versions/  
alembic.ini  
.env.example  
.gitignore  
README.md  
docker-compose.yml  
pyproject.toml

Requisitos específicos:

Usa pyproject.toml para manejar configuración del proyecto y dependencias.  
Configura Ruff en pyproject.toml.  
Configura Pytest en pyproject.toml.  
Configura Alembic para que lea la URL de base de datos desde la configuración del proyecto o variables de entorno.  
Crea un archivo .env.example con las variables necesarias.  
Crea una configuración centralizada en app/core/config.py usando Pydantic Settings.  
Crea app/db/session.py con el engine, SessionLocal o equivalente usando SQLAlchemy 2.0.  
Crea app/db/base.py preparado para importar modelos más adelante.  
Crea app/main.py con la instancia de FastAPI y registro del router principal.  
Crea app/api/v1/router.py para agrupar rutas de la versión 1.  
Crea app/api/v1/endpoints/health.py con un endpoint GET /health que devuelva estado OK.  
Crea una prueba para validar el endpoint /health.  
Crea docker-compose.yml con un servicio PostgreSQL listo para desarrollo local.  
Crea README.md con pasos para:  
instalar dependencias.  
configurar variables de entorno.  
levantar PostgreSQL.  
ejecutar migraciones.  
levantar el servidor.  
ejecutar pruebas.  
ejecutar Ruff.

Restricciones:

No implementes modelos de usuario, producto, pedido ni detalle de pedido.  
No implementes schemas de negocio.  
No implementes servicios de negocio.  
No implementes repositorios de negocio.  
No implementes autenticación JWT todavía.  
No implementes registro ni login.  
No implementes CRUD de productos.  
No implementes creación ni consulta de pedidos.  
No agregues lógica de dominio.  
No generes datos seed.  
No agregues migraciones de tablas de negocio.

Resultado esperado:

El proyecto debe quedar listo para ejecutarse localmente.  
La API debe responder en /api/v1/health.  
Las pruebas deben pasar.  
La estructura debe quedar preparada para implementar las historias de usuario en tareas posteriores.  
El código debe ser claro, tipado y fácil de extender.

Trabaja paso a paso.  
Antes de modificar archivos, revisa si ya existe una estructura previa.  
Si el proyecto está vacío, crea la estructura desde cero.  
Si ya existen archivos, respeta lo existente y modifica lo mínimo necesario.  
Al final, entrega un resumen de los archivos creados o modificados y los comandos necesarios para validar que la base técnica funciona.
```

## 3. CLI Agents

```
Actúa como desarrollador backend senior usando un flujo de trabajo basado en Git.

Voy a entregarte un conjunto de historias de usuario para implementar en un backend FastAPI de seguimiento de pedidos.

Quiero que trabajes en modo plan antes de modificar archivos.

Objetivo:

Implementar las historias de usuario una por una, usando una rama Git independiente por cada historia de usuario.

Reglas de trabajo:

1. No implementes varias historias en una misma rama.
2. No mezcles cambios de historias diferentes.
3. Antes de implementar, analiza todas las historias de usuario.
4. Identifica dependencias técnicas entre historias.
5. Propón un orden de implementación. 
6. Cada historia debe tener su propia rama.
7. Cada rama debe tener un nombre claro usando el formato:  
    feature/
8. Antes de crear una rama, verifica la rama actual.
9. Usa develop como rama base de trabajo.
10. Si develop no existe, propón crearla desde main.
11. Cada nueva rama debe partir desde develop actualizado.
12. Después de implementar una historia, ejecuta las pruebas relacionadas.
13. Ejecuta también la suite completa de pruebas si los cambios afectan módulos compartidos.
14. Ejecuta Ruff para revisar formato y linting.
15. No hagas merge automáticamente sin confirmación.
16. No avances a la siguiente historia si la actual no pasa pruebas.
17. No hagas cambios fuera del alcance de la historia actual.
18. No implementes funcionalidades futuras “por adelantado”.
19. Si una historia requiere otra como dependencia, indícalo antes de implementarla.
20. Al terminar cada historia, deja un resumen claro de:  
    archivos modificados.  
    endpoints agregados o cambiados.  
    modelos agregados o cambiados.  
    migraciones agregadas.  
    pruebas creadas.  
    comandos ejecutados.  
    resultado de pruebas.  
    commit sugerido.

Flujo esperado por cada historia:

1. Cambiar a develop.
2. Actualizar develop.
3. Crear una rama nueva para la historia.
4. Implementar la historia.
5. Crear o actualizar pruebas.
6. Ejecutar pruebas.
7. Ejecutar Ruff.
8. Corregir errores si aparecen.
9. Preparar commit.
10. Reportar resultado.
11. Esperar confirmación antes de continuar con la siguiente historia.
    
Comandos esperados, ajusta según el estado real del repositorio:

git checkout develop  
git pull  
git checkout -b feature/

Luego de implementar:

pytest  
ruff check .  
ruff format --check .

Si todo pasa:

git status  
git add .  
git commit -m "feat: implement "

Importante:

Antes de ejecutar cambios, entrégame un plan con:  
orden de implementación.  
dependencias entre historias.  
nombre de rama propuesto por historia.  
alcance técnico de cada historia.  
pruebas esperadas por historia.  
riesgos de conflicto entre ramas.

No empieces a modificar archivos hasta que apruebe el plan.
```

## 4. Cloud Agent

```
Actúa como revisor técnico senior de backend Python.

Revisa esta Pull Request de una API FastAPI para seguimiento de pedidos.

Contexto del proyecto:

La aplicación gestiona usuarios, autenticación, productos y pedidos.  
Esta PR implementa la historia de usuario relacionada con gestión de productos.  
La rama base es develop.  
La rama de trabajo es feature/products-crud.

Alcance esperado de la historia:

Como administrador, quiero crear, consultar, actualizar y desactivar productos para gestionar el catálogo disponible para pedidos.

Criterios de aceptación esperados:

Given un usuario administrador autenticado,  
When envía una solicitud válida para crear un producto,  
Then el producto se crea correctamente con nombre, descripción, precio, stock y estado activo.

Given un usuario no administrador autenticado,  
When intenta crear, actualizar o desactivar un producto,  
Then la API debe responder con error de autorización.

Given un producto existente,  
When se consulta por id,  
Then la API debe devolver su información completa.

Given una lista de productos,  
When se consulta el catálogo,  
Then la API debe devolver productos paginados o una lista controlada.

Given un producto asociado a pedidos existentes,  
When se intenta eliminar,  
Then el producto no debe eliminarse físicamente y debe marcarse como inactivo.

Given datos inválidos,  
When se envía una solicitud con precio negativo, stock negativo o nombre vacío,  
Then la API debe responder con errores de validación claros.

Revisa específicamente:

1. Correcta separación entre routers, schemas, models, services y repositories.
2. Uso adecuado de SQLAlchemy 2.0.
3. Uso correcto de Pydantic para entrada y salida.
4. Validaciones de negocio.
5. Manejo de errores HTTP.
6. Control de autorización por rol admin.
7. Consistencia de nombres.
8. Pruebas automatizadas.
9. Casos borde no cubiertos.
10. Riesgos de seguridad.
11. Posibles problemas de concurrencia con stock.
12. Compatibilidad con Alembic.
13. Cumplimiento del alcance de la historia.
    
No propongas cambios fuera del alcance de esta historia.

Entrega la revisión en este formato:

Resultado general:  
Aprobada, aprobada con observaciones o requiere cambios.

Hallazgos bloqueantes:  
Lista de problemas que deben corregirse antes de hacer merge.

Hallazgos no bloqueantes:  
Lista de mejoras recomendadas.

Pruebas faltantes:  
Casos que deberían agregarse.

Sugerencias de cambio:  
Indica archivos o secciones donde conviene ajustar código.

Decisión final:  
Indica si esta PR está lista para merge o no.

---

Corrige esta Pull Request según los comentarios de revisión.

Reglas:

1. Mantén el alcance limitado a la historia de gestión de productos.
2. No agregues funcionalidades de pedidos, autenticación avanzada ni usuarios fuera de lo necesario para esta PR.
3. Corrige los hallazgos bloqueantes primero.
4. Agrega pruebas para los casos faltantes señalados en la revisión.
5. Ejecuta la suite de pruebas.
6. Ejecuta Ruff.
7. Deja un resumen de los cambios aplicados.
8. No cierres ni fusiones la PR.
9. Solicita una nueva revisión cuando termines.
```