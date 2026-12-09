# Bienal del Chaco — Landing Page + Sistema de Votación Antifraude por QR

Sitio web para la **Bienal Internacional de Escultura del Chaco**: una landing pública con el archivo de ediciones, el catálogo de escultores y obras, un panel de administración y un sistema de votación presencial donde el QR de cada obra caduca y rota para que solo se pueda votar estando frente a la escultura.

---

## Capturas

|                              Landing Page                              |                                      Votación por QR                                       |
| :--------------------------------------------------------------------: | :----------------------------------------------------------------------------------------: |
| ![Hero de la landing con la nube de puntos](docs/screenshots/hero.png) | ![Modal de obra con QR dinámico y datos de la escultura](docs/screenshots/votacion-qr.png) |

---

## Cómo funciona la votación

1. El **operador QR** (`visualizadorQR`) abre la ficha de una obra y el frontend pide un token al backend.
2. El backend firma un **JWT con `SECRET_KEY_QR`**, válido **60 segundos** y atado al `obra_id`.
3. El frontend arma la URL `/Esculturas/{id}/{token}` y la muestra como QR. Cada **50 segundos** pide un token nuevo, así que el código impreso nunca queda viejo.
4. El visitante escanea el QR **frente a la obra**. Si el token expiró o no corresponde a esa obra, la página lo rechaza.
5. Para votar necesita sesión: si no la tiene, se lo redirige al login y vuelve a la misma obra.
6. El voto viaja con el token QR y la sesión. El backend exige token vigente, obra correcta y **un solo voto por usuario y obra**.
7. Al confirmar se recalculan los agregados de la obra y la pantalla agradece el voto.

```mermaid
sequenceDiagram
    autonumber
    actor OP as Operador QR
    actor V as Visitante
    participant FE as Next.js
    participant API as FastAPI
    participant DB as MySQL

    OP->>FE: Abre la ficha de la obra
    FE->>API: GET /qr?obra_id (sesión visualizadorQR)
    API->>API: Valida rol y existencia de la obra
    API-->>FE: qr_token (JWT, TTL 60 s)
    FE->>FE: Renderiza /Esculturas/{id}/{token}

    loop Renovación cada 50 s
        FE->>API: GET /qr?obra_id
        API-->>FE: qr_token nuevo
    end

    V->>FE: Escanea el QR
    FE->>API: GET /qr/verify?token&obra_id
    alt Token vigente y de la obra
        API-->>FE: expirado: false
        FE->>API: GET /votos/{usuario}/{obra}
        API-->>FE: voto previo o 404
    else Token expirado, falso o de otra obra
        API-->>FE: expirado: true / 401
        FE-->>V: "El QR expiró"
    end

    V->>FE: Elige estrellas y confirma
    alt Sin sesión
        FE-->>V: Redirige a /login?next=...
    else Con sesión
        FE->>API: POST /votos (usuario, obra, estrellas, qr_token)
        API->>API: Valida sesión, token, obra y voto único
        alt Voto válido
            API->>DB: INSERT voto + recálculo de agregados
            DB-->>API: OK
            API-->>FE: 200
            FE-->>V: ¡Gracias por tu voto!
        else Token vencido, ajeno o duplicado
            API-->>FE: 401 / 403 / 409
            FE-->>V: Escaneá el QR nuevamente
        end
    end
```

**Garantías del mecanismo**

- Token firmado en el servidor con `SECRET_KEY_QR` (HS256); el cliente nunca conoce la clave.
- Expiración de 60 segundos y renovación cada 50.
- Verificación del `obra_id` del token contra la obra de la URL.
- Un voto por usuario y obra; el backend responde `409` ante un duplicado.
- Sin token QR válido no se registra el voto, aunque haya sesión.

---

## Arquitectura y despliegue

Frontend y backend corren como contenedores separados en **Azure Container Apps** y comparten la red del entorno administrado. La persistencia vive en **Azure Database for MySQL – Flexible Server**; las imágenes se sirven desde **Cloudinary**. El pipeline publica imágenes en **GHCR** y despliega con OIDC desde GitHub Actions.

![Diagrama de bloques de la arquitectura y el despliegue](docs/screenshots/arquitectura.png)

---

## Stack

### Frontend

- **Next.js 14** (App Router, Server Actions) y **React 18**.
- **Tailwind CSS** + **shadcn/ui** para la interfaz.
- **Google Model Viewer** para los modelos 3D en las fichas de obra.
- **NextAuth** para la sesión.

### Backend

- **FastAPI** con validación por **Pydantic**.
- **SQLAlchemy 2** sobre **MySQL 8.4**.
- **python-jose** para JWT de sesión y de QR; **passlib** + **bcrypt** para contraseñas.

### Datos, media y despliegue

- **Azure Database for MySQL – Flexible Server** para persistencia.
- **Cloudinary** como CDN de imágenes.
- **Azure Container Apps** para frontend y backend.
- **GitHub Actions** + **GHCR** para CI/CD con autenticación OIDC.
- **Log Analytics** para logs y métricas del entorno.

---

## Desarrollo local

### Requisitos

- Docker con Compose v2 (o un runtime compatible).
- Node.js 20 o superior, solo para el wrapper de arranque.

No hace falta instalar MySQL ni Python en el host, ni crear un entorno virtual, ni editar archivos `.env`.

### Arranque

```sh
node scripts/dev.mjs
```

La primera vez genera `.env` con contraseñas y claves aleatorias de desarrollo, compila las imágenes y tarda unos minutos. Las siguientes son inmediatas.

También podés usar `docker compose up --build` después de que `.env` exista.

Una vez arriba:

- Frontend: <http://localhost:3010>
- API: <http://127.0.0.1:8000>
- Swagger: <http://127.0.0.1:8000/docs>
- MySQL: `127.0.0.1:3307` (solo para inspección local)

Compose levanta MySQL 8.4, aplica migraciones y carga los datos semilla de forma automática. No hay pasos manuales de base de datos.

### Credenciales semilla

- `admin@admin.com` / `admin`
- `visualizador@qr.com` / `visualizador`
- `prueba@hotmail.com` / `1234`

El registro público siempre crea usuarios con rol `votante`.

### Comandos útiles

```sh
# Ver logs
node scripts/dev.mjs logs -f

# Bajar los servicios
node scripts/dev.mjs down

# Borrar también la base de datos y volver a sembrar
node scripts/dev.mjs down -v
node scripts/dev.mjs

# Reconstruir después de cambiar package.json o requirements.txt
node scripts/dev.mjs up --build
```

Los secretos de `.env` son solo para desarrollo. En producción se configuran por variables de entorno y los seeds quedan apagados.

### Probar QR desde el celular

1. PC y celular en la misma red Wi-Fi.
2. Abrir el frontend con la IP de la PC, por ejemplo `http://192.168.100.11:3010`, no `localhost`.
3. Permitir el puerto 3010 en el firewall de Windows (requiere admin):
   ```powershell
   New-NetFirewallRule -DisplayName "Bienal frontend 3010" -Direction Inbound -Protocol TCP -LocalPort 3010 -Action Allow
   ```
4. El QR debe contener `http://<IP-LAN>:3010/Esculturas/<id>/<token>`, nunca `localhost`.
