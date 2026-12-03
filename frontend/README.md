# Frontend — Next.js

Frontend del sistema de gestión de la Bienal Internacional de Escultura del Chaco, desarrollado con Next.js 14.

## Requisitos previos

* Node.js 20 o superior

## Configuración del entorno de desarrollo

### 1. Instalar las dependencias

```powershell
cd frontend
npm install
```

### 2. Configurar las variables de entorno

```powershell
Copy-Item .env.example .env
```

Variables documentadas en `.env.example`:

```plaintext
NEXT_PUBLIC_API=http://127.0.0.1:8000
NEXTAUTH_URL=http://localhost:3010
SECRET=
SECRET_KEY=
NEXT_PUBLIC_APP_URL=
```

* `NEXT_PUBLIC_API`: URL del backend FastAPI.
* `NEXTAUTH_URL`: URL pública del frontend. Debe coincidir con el puerto real; si se habilita Google login, debe ser la URL pública accesible.
* `SECRET_KEY`: debe ser igual al `SECRET_KEY` del backend (el middleware verifica el JWT con esta clave).
* `NEXT_PUBLIC_APP_URL`: opcional. Si está vacía, el QR usa `window.location.origin`. En LAN/producción, fijar la URL accesible sin barra final (ej. `http://192.168.100.11:3010`).

### 3. Ejecutar el servidor de desarrollo

```powershell
npm run dev -- -H 0.0.0.0 -p 3010
```

El frontend queda disponible en `http://localhost:3010`. Se usa el puerto **3010** porque el 3000 puede estar ocupado por otros servicios (en esta máquina lo usa `wslrelay`).

> **Advertencia:** no ejecutar `next build` con `next dev` corriendo; reemplaza la carpeta `.next` y produce 404 de chunks. Reiniciar el dev server después del build.

## Probar QR desde el celular

1. PC y celular en la misma red Wi-Fi.
2. Abrir el frontend en la PC con `http://<IP-LAN>:3010` (ej. `http://192.168.100.11:3010`), no `localhost`.
3. Permitir el puerto 3010 en el firewall de Windows (requiere admin):
   ```powershell
   New-NetFirewallRule -DisplayName "Bienal frontend 3010" -Direction Inbound -Protocol TCP -LocalPort 3010 -Action Allow
   ```
4. El QR debe contener `http://<IP-LAN>:3010/Esculturas/<id>/<token>`, nunca `localhost`.
