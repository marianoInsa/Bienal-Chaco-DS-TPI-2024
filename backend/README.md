# Backend con FastAPI

Backend del sistema de gestión de la Bienal Internacional de Escultura del Chaco.

## Desarrollo local

El backend no se levanta solo: forma parte del stack de Compose de la raíz.

```sh
docker compose up --build
```

Eso levanta MySQL 8.4, aplica migraciones, carga los seeds y publica la API en <http://127.0.0.1:8000>. Documentación interactiva: <http://127.0.0.1:8000/docs>.

No hace falta crear la base a mano ni editar `.env`: el compose trae valores de desarrollo.

### Credenciales semilla

- `admin@admin.com` / `admin`
- `visualizador@qr.com` / `visualizador`
- `prueba@hotmail.com` / `1234`

El registro público siempre crea usuarios con rol `votante`.

## Tests

Los unitarios no necesitan base de datos:

```sh
cd backend
.venv/Scripts/python.exe -m pytest tests/unit -q
```

Los de integración usan el MySQL del compose, publicado en `127.0.0.1:3307`:

```sh
$env:DB_HOST="127.0.0.1"; $env:DB_PORT="3307"; $env:DB_USER="root"
$env:DB_PASSWORD="devroot"; $env:DB_NAME="bienaldb"; $env:DB_SSL="false"
.venv/Scripts/python.exe -m pytest tests/integration -q
```

## Configuración

Variables principales:

- `DB_*`: conexión a MySQL.
- `SECRET_KEY`: firma los JWT de sesión. Debe coincidir con el frontend.
- `SECRET_KEY_QR`: firma los tokens de los QR dinámicos.
- `ALGORITHM` y `ACCESS_TOKEN_EXPIRE_MINUTES`: algoritmo y vigencia de sesión.
- `CLOUDINARY_*`: almacenamiento de imágenes.
- `RUN_MIGRATIONS` / `RUN_SEEDS`: se apagan por defecto en producción.

## Gestión de dependencias

Agregá la dependencia a `requirements.txt` con versión fija (`==`) y reconstruí:

```sh
docker compose up --build
```
