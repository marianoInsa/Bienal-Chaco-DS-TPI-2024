# Bienal Internacional de Escultura del Chaco - Sistema de Gestión Integral

Un sistema web moderno de arquitectura en tres capas diseñado para optimizar la gestión y enriquecer la experiencia de la **Bienal Internacional de Escultura del Chaco**. La plataforma centraliza la administración de eventos, perfiles de escultores y obras de arte, introduciendo un innovador sistema de votación segura mediante códigos QR dinámicos para el público.

Despliegue oficial: [two024-10-tpi-1.onrender.com](https://two024-10-tpi-1.onrender.com)

---

## 🚀 Características Principales

*   **Gestión Integral de Eventos y Catálogos:** Operaciones CRUD completas para la administración de las distintas ediciones de la Bienal, perfiles detallados de escultores (biografías, contacto) y registro de esculturas con control de fases de creación.
*   **Sistema de Votación con QR Dinámico:** Mecanismo antifraude donde cada obra física expone una interfaz que genera un código QR cifrado con JWT. El token expira y se actualiza de forma automática cada 60 segundos, impidiendo votaciones remotas o malintencionadas.
*   **Visualización 3D Interactiva:** Integración nativa de modelos tridimensionales para renderizar las esculturas directamente en el navegador.
*   **Autenticación Segura:** Control de accesos y protección de votaciones mediante JSON Web Tokens (JWT) con algoritmos avanzados de encriptación y hashes robustos para contraseñas.
*   **Optimización de Recursos en la Nube:** Almacenamiento e indexación eficiente de imágenes mediante una CDN externa para garantizar tiempos mínimos de respuesta y alta disponibilidad.

---

## 🛠️ Stack Tecnológico

El sistema se divide bajo un esquema desacoplado y moderno, utilizando herramientas de alto rendimiento industrial:

### Frontend
*   **Next.js:** Framework de React para el renderizado del lado del servidor (SSR) y optimización SEO.
*   **Tailwind CSS & Shadcn UI:** Estilizado responsivo, modular y componentes de UI altamente pulidos.
*   **Google Model Viewer:** Renderizado interactivo de elementos en formato 3D.

### Backend
*   **FastAPI:** Framework asíncrono en Python con alto rendimiento, tipado estricto y documentación interactiva automática.
*   **SQLAlchemy:** ORM de abstracción de datos para desacoplar la lógica de negocio de las consultas físicas.
*   **Seguridad:** `python-jose` (Manejo de JWT), `bcrypt` y `passlib` (Hash de credenciales).

### Infraestructura y Base de Datos
*   **MySQL:** Motor de base de datos relacional para consistencia analítica de datos.
*   **Cloudinary:** CDN para optimización y hosting de contenido multimedia.
*   **Aiven:** Hosting administrado y seguro para la capa de persistencia.
*   **Render:** Plataforma Cloud PaaS para el despliegue del frontend y el backend.

---

## 📐 Arquitectura de Software

La aplicación implementa una **Arquitectura en 3 Capas** (Presentación, Lógica de Negocio y Persistencia), articulada a través de rigurosos patrones de diseño de software:

```
[ Cliente: Next.js ] <--- HTTP/JSON ---> [ API: FastAPI (Routes) ]
│
[ Controllers (Negocio) ]
│
[ Models / DTOs (Data) ]
│
[ BD: MySQL en Aiven ]
```

1.  **Modelo-Vista-Controlador (MVC):** Desacoplamiento estricto donde las `/routes` exponen los endpoints, los `/controllers` procesan las reglas de negocio y los `/models` gestionan las estructuras relacionales.
2.  **Data Transfer Object (DTO):** Implementado mediante esquemas de validación de *Pydantic* en `/dtos`, garantizando contratos estricto de entrada/salida de datos y filtrando campos sensibles.
3.  **Repository Pattern:** Aislamiento de la manipulación de base de datos dentro de los controladores para permitir un intercambio transparente de la capa de datos si fuera necesario.
4.  **Singleton:** Gestión centralizada y de instancia única de la conexión al *engine* de la base de datos en `/config`, optimizando el pool de conexiones del servidor.

---

## 🔒 Mecanismos Técnicos Clave

### Algoritmo de Generación de QR Dinámico
Para asegurar que los votantes se encuentren físicamente frente a la obra de arte, el sistema encapsula la lógica en el backend utilizando firmas criptográficas temporales:

```python
# Flujo conceptual de validación de tokens QR en FastAPI
def create_qr_token(obra_id: int):
    expiration = datetime.utcnow() + timedelta(minutes=1)
    payload = {"obra_id": obra_id, "exp": expiration}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verify_qr_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload["obra_id"]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="El código QR ha expirado.")
```

---

## 💻 Desarrollo local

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
