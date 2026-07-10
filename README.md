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

## 💻 Desarrollo e Instalación

### Requisitos previos
* Python 3.10 o superior
* Node.js 18.x o superior
* Instancia de MySQL

### Backend Setup
1. Navega al directorio del backend e instala las dependencias:
```bash
pip install -r requirements.txt
```
2. Configura las variables de entorno (`.env`) con tus credenciales de MySQL, Cloudinary y tu clave secreta de firma JWT.
3. Ejecuta el script de semilla para poblar la base de datos con las imágenes optimizadas de Cloudinary:
```bash
python seed.py
```
4. Inicia el servidor asíncrono con Uvicorn:
```bash
uvicorn main:app --reload
```

### Frontend Setup
1. Navega al directorio del frontend e instala los módulos de Node:
```bash
npm install
```
2. Configura la URL del API local en tu entorno configurando la correspondiente variable de entorno.
3. Ejecuta el servidor de desarrollo:
```bash
npm run dev
```
