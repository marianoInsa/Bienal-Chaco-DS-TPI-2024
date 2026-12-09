# Backend de la Bienal del Chaco

API REST en FastAPI de la Bienal Internacional de Escultura del Chaco: auth, CRUD de usuarios/autores/eventos/obras/contactos, listado de imágenes, votación por QR y `/health`.
## Organización
- `routes/`: HTTP, rutas y roles; `controllers/`: negocio.
- `models/`: SQLAlchemy; `dtos/`: Pydantic; `config/`: DB, servicios y migraciones.
- `utils/`: JWT y helpers; `seeds/` y `migrations/`: datos iniciales y esquema.

## Endpoints
- Auth: `POST /register`, `POST /login`. Usuarios: `GET|POST /usuarios`, `GET|PATCH|DELETE /usuarios/{id}`.
- Autores: `GET|POST /autores`, `GET|PATCH|DELETE /autores/{id}`. Eventos: `GET|POST /eventos`, `GET|PATCH|DELETE /eventos/{edicion}`.
- Obras: `GET|POST /obras`, `GET|PATCH|DELETE /obras/{id}`, `GET /obras/nombre/{nombre_obra}`.
- Imágenes: `GET /imagenes/cloudinary` (admin). Contactos: `GET|POST /contactos`, `GET|PATCH|DELETE /contactos/{id}`.
- Votos: `POST /votos`, `GET|PATCH|DELETE /votos/{usuario_id}/{obra_id}`.
- QR: `GET /qr?obra_id=`, `GET /qr/verify?token=&obra_id=`. Salud: `GET /health`, `GET /`.

## Votación por QR
`GET /qr` exige rol `admin` o `visualizadorQR`, valida la obra y devuelve un JWT firmado con `SECRET_KEY_QR` que vence a los 60 s. `POST /votos` exige sesión del usuario que vota (admin puede operar por otros) y un `qr_token` válido para ese `obra_id`.
`GET /qr/verify` responde `expirado: true` si venció. Errores: 401 token inválido/expirado/de otra obra, 403 rol o usuario ajeno, 409 voto duplicado.

## Desarrollo local
El backend forma parte del stack de Compose de la raíz:

```sh
node scripts/dev.mjs
```

Genera `.env`, levanta MySQL 8.4, aplica migraciones, carga seeds y publica la API en <http://127.0.0.1:8000> (docs en `/docs`). No hace falta crear la base a mano.
Credenciales: `admin@admin.com` / `admin`, `visualizador@qr.com` / `visualizador`, `prueba@hotmail.com` / `1234`. El registro público crea `votante`.

## Tests
Unitarios (sin base de datos):
```sh
cd backend; .venv/Scripts/python.exe -m pytest tests/unit -q
```

Integración (MySQL del compose en `127.0.0.1:3307`):
```sh
$env:DB_HOST="127.0.0.1"; $env:DB_PORT="3307"; $env:DB_USER="root"
$env:DB_PASSWORD=(Get-Content ..\.env | Select-String '^DB_PASSWORD=').Line.Split('=',2)[1]
$env:DB_NAME="bienaldb"; $env:DB_SSL="false"
.venv/Scripts/python.exe -m pytest tests/integration -q
```

## Configuración y dependencias
`DB_*` (`DB_SSL` incluido), `SECRET_KEY` (JWT de sesión, compartido con el frontend), `SECRET_KEY_QR` (QR), `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `CLOUDINARY_*`, `CORS_ORIGINS`, `APP_ENV`, `RUN_MIGRATIONS` y `RUN_SEEDS`.
Versiones fijas en `requirements.txt`; tras cambiarlas, `node scripts/dev.mjs up --build`.
