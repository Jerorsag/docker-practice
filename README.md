# Taller - Dockerfile, Docker Compose y Pruebas en Contenedores

Aplicacion de gestion de tareas construida con FastAPI y PostgreSQL, contenerizada con Docker y orquestada con Docker Compose.

## Tecnologias

- **Python 3.11** con **FastAPI**
- **PostgreSQL 16** como base de datos
- **SQLAlchemy** como ORM
- **Docker** y **Docker Compose** para contenerizacion
- **pytest** para pruebas unitarias

## Estructura del proyecto

```
docker/
├── app/
│   ├── main.py           # Endpoints de la API
│   ├── models.py         # Modelo de base de datos (Task)
│   ├── database.py       # Configuracion de conexion a la DB
│   ├── conftest.py       # Configuracion de pruebas (SQLite en memoria)
│   ├── test_main.py      # Pruebas unitarias
│   └── requirements.txt  # Dependencias Python
├── Dockerfile            # Imagen de la aplicacion
└── docker-compose.yml    # Orquestacion de servicios
```

## Endpoints de la API

| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| GET | `/` | Verifica que la API esta funcionando |
| GET | `/tasks` | Lista todas las tareas |
| POST | `/tasks` | Crea una nueva tarea |
| GET | `/tasks/{id}` | Obtiene una tarea por ID |
| PUT | `/tasks/{id}` | Actualiza titulo, descripcion o estado de una tarea |
| DELETE | `/tasks/{id}` | Elimina una tarea por ID |

### Ejemplo de cuerpo para crear una tarea

```json
{
  "title": "Comprar leche",
  "description": "Leche entera"
}
```

### Ejemplo de cuerpo para actualizar una tarea

```json
{
  "title": "Nuevo titulo",
  "completed": true
}
```

## Dockerfile

Construye la imagen de la aplicacion en 5 pasos:

1. Parte de `python:3.11-slim` como imagen base oficial
2. Define `/app` como directorio de trabajo
3. Copia e instala las dependencias (`requirements.txt`) antes del codigo para aprovechar la cache de capas
4. Copia el codigo fuente
5. Expone el puerto `8000` e inicia la aplicacion con `uvicorn`

## Docker Compose

Define dos servicios:

### `db` (PostgreSQL)
- Imagen oficial `postgres:16-alpine`
- Variables de entorno: usuario, contrasena y nombre de base de datos
- Volumen persistente `postgres_data` para no perder datos al reiniciar
- Healthcheck con `pg_isready` para confirmar que esta listo antes de iniciar la app

### `app` (FastAPI)
- Se construye desde el `Dockerfile` local
- Recibe la URL de conexion a la base de datos por variable de entorno (`DATABASE_URL`)
- Depende de `db` con `condition: service_healthy`, por lo que espera a que la base de datos este lista
- Expone el puerto `8000` al host

## Comandos principales

### Construir la imagen

```bash
docker build -t mi-app:v1 .
docker images mi-app
```

### Levantar los servicios

```bash
docker compose up -d
docker compose ps
```

### Verificar que la API responde

```bash
curl http://localhost:8000/
```

### Ejecutar pruebas dentro del contenedor (contenedor en ejecucion)

```bash
docker compose exec app pytest -v
```

### Ejecutar pruebas con contenedor temporal

```bash
docker compose run --rm app pytest -v
```

### Reconstruir solo la aplicacion sin detener la base de datos

```bash
docker compose up -d --build app
```

## Pruebas unitarias

Las pruebas usan SQLite en memoria para no depender de PostgreSQL, lo que permite ejecutarlas en cualquier entorno. Hay 10 pruebas en total:

| Prueba | Descripcion |
|--------|-------------|
| `test_root` | Verifica que el endpoint raiz responde correctamente |
| `test_crear_tarea` | Crea una tarea y valida los campos devueltos |
| `test_listar_tareas_vacio` | Lista tareas cuando no hay ninguna |
| `test_listar_tareas_con_datos` | Lista tareas cuando existen varias |
| `test_obtener_tarea` | Obtiene una tarea existente por ID |
| `test_obtener_tarea_no_existe` | Devuelve 404 si la tarea no existe |
| `test_eliminar_tarea` | Elimina una tarea y verifica que ya no existe |
| `test_eliminar_tarea_no_existe` | Devuelve 404 al eliminar una tarea inexistente |
| `test_actualizar_tarea` | Actualiza titulo y estado de una tarea existente |
| `test_actualizar_tarea_no_existe` | Devuelve 404 al actualizar una tarea inexistente |
