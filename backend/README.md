# Backend con FastAPI

Backend del sistema de gestión de la Bienal Internacional de Escultura del Chaco, desarrollado con FastAPI.

## Requisitos previos

* Python 3.12 (ver `.python-version`)
* MySQL 8.0.29 o superior

## Configuración del entorno de desarrollo

### 1. Crear y activar el entorno virtual

```powershell
cd backend
uv venv venv --python 3.12
.\venv\Scripts\Activate.ps1
```

En Linux/macOS:

```sh
uv venv venv --python 3.12
source venv/bin/activate
```

> [!NOTE]
> Si Windows bloquea la activación del entorno, ejecuta una vez:
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### 2. Instalar las dependencias

```sh
uv pip install -r requirements.txt
```

### 3. Crear la base de datos

```sql
CREATE DATABASE bienaldb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

La base de datos usa triggers. Si el usuario de la aplicación no tiene privilegios de administrador, habilita su creación:

```sql
SET GLOBAL log_bin_trust_function_creators = 1;
```

O usa el usuario `root` en desarrollo local.

### 4. Configurar las variables de entorno

Copia el archivo de ejemplo y completa los valores:

```powershell
Copy-Item .env.example .env
```

Variables documentadas en `.env.example`:

```plaintext
DB_USER=
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=bienaldb
SECRET_KEY=
SECRET_KEY_QR=
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
CLOUDINARY_CLOUD_NAME=
CLOUDINARY_API_KEY=
CLOUDINARY_API_SECRET=
```

* `DB_*`: conexión a MySQL.
* `SECRET_KEY`: firma los JWT de sesión.
* `SECRET_KEY_QR`: firma los tokens de los códigos QR dinámicos.
* `ALGORITHM` y `ACCESS_TOKEN_EXPIRE_MINUTES`: algoritmo y vigencia de los tokens.
* `CLOUDINARY_*`: almacenamiento de imágenes en Cloudinary.

### 5. Ejecutar la aplicación

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Las migraciones y los datos semilla se aplican automáticamente al iniciar la aplicación (`lifespan`). Ambas operaciones son idempotentes.

Documentación interactiva: <http://127.0.0.1:8000/docs>

### Credenciales semilla

* `admin@admin.com` / `admin`
* `visualizador@qr.com` / `visualizador`
* `prueba@hotmail.com` / `1234`

El registro público siempre crea usuarios con rol `votante`.

## Gestión de dependencias

Instalar una dependencia nueva:

```sh
uv pip install nombre_dependencia
```

Luego agrégala a `requirements.txt` con su versión fija (`==`).
