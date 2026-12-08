# Frontend — Next.js

Frontend del sistema de gestión de la Bienal Internacional de Escultura del Chaco, desarrollado con Next.js 14.

## Desarrollo local

El frontend forma parte del stack de Compose de la raíz:

```sh
node scripts/dev.mjs
```

Queda disponible en <http://localhost:3010>. El script genera `.env` con secretos de desarrollo y levanta backend y MySQL.

Variables relevantes:

- `API_URL`: URL interna del backend para Server Actions. En Compose es `http://backend:8000`.
- `SECRET_KEY`: debe coincidir con el backend; el middleware verifica el JWT con esta clave.
- `NEXT_PUBLIC_APP_URL`: opcional. Si está vacía, el QR usa `window.location.origin`. En LAN, fijar la URL accesible sin barra final.

## Probar QR desde el celular

1. PC y celular en la misma red Wi-Fi.
2. Abrir el frontend con la IP de la PC, por ejemplo `http://192.168.100.11:3010`, no `localhost`.
3. Permitir el puerto 3010 en el firewall de Windows (requiere admin):
   ```powershell
   New-NetFirewallRule -DisplayName "Bienal frontend 3010" -Direction Inbound -Protocol TCP -LocalPort 3010 -Action Allow
   ```
4. El QR debe contener `http://<IP-LAN>:3010/Esculturas/<id>/<token>`, nunca `localhost`.

## Build

```sh
cd frontend
npm run build
```

No ejecutar `next build` con `next dev` corriendo sobre el mismo `.next`.
