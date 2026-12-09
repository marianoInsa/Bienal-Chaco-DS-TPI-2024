# Frontend de la Bienal del Chaco

Servicio de la Bienal Internacional de Escultura del Chaco: landing pública, archivo de ediciones,
catálogo de autores y obras, ficha con voto por estrellas, panel admin y pantalla QR de votación. Backend FastAPI en `../backend`.

## Rutas

- Público: `/` (landing), `/ediciones`, `/autores`, `/Esculturas` (catálogo y modal de obra; el QR solo aparece para `visualizadorQR`).
- Auth: `/login`, `/register`; voto por QR: `/Esculturas/[id]/[token]`.
- Admin (rol `admin`): `/admin`, `/admin/esculturas`, `/admin/escultores`, `/admin/events`.

## API

- Server Actions (`"use server"`) hacen `fetch` a `API_URL` en runtime (`src/lib/api.ts`).
- Sesión: JWT propio en la cookie `access_token`. `src/middleware.ts` verifica firma HMAC-SHA256 y `exp` con `SECRET_KEY`; `/admin/*` exige rol `admin`. No usa NextAuth.
- `src/lib/auth.ts` lee la cookie y `getAuthHeaders()` arma `Authorization: Bearer`.

## Flujo QR

1. `getQRToken(id)` llama a `/qr?obra_id=...` y devuelve el token.
2. URL: `NEXT_PUBLIC_APP_URL` (o `window.location.origin`) + `/Esculturas/{id}/{token}`.
3. QR con `qrcode.react` (`QRCodeSVG`); se renueva cada 50 s y admite pantalla completa.
4. El celular escanea; la ficha valida con `/qr/verify` y se vota con estrellas. Sin sesión redirige a `/login?next=...`.

## Variables de entorno

- `API_URL`: base del backend para Server Actions (Compose: `http://backend:8000`).
- `SECRET_KEY`: igual al backend; verifica el JWT en el middleware.
- `NEXT_PUBLIC_APP_URL`: opcional, sin barra final; si falta se usa el origen actual. En LAN, la IP de la PC.

## Desarrollo local

```sh
node scripts/dev.mjs   # desde la raíz; stack Compose en http://localhost:3010
```

Genera `.env` con secretos de desarrollo si falta. Puerto 3010.

## Tests

`npm run test:unit` (Vitest), `npm run test:e2e` (Playwright, requiere stack arriba), `npm run lint`.
E2E en `e2e/` (`auth`, `vote`, `qr-mobile`) contra `http://127.0.0.1:3010`.

## Build

`npm run build` (output standalone). No correr build con `next dev` sobre el mismo `.next`.

## Probar QR desde el celular

1. PC y celular en la misma red Wi-Fi.
2. Abrir el frontend con la IP de la PC, por ejemplo `http://192.168.100.11:3010`, no `localhost`.
3. Permitir el puerto 3010 en el firewall de Windows (requiere admin):
   ```powershell
   New-NetFirewallRule -DisplayName "Bienal frontend 3010" -Direction Inbound -Protocol TCP -LocalPort 3010 -Action Allow
   ```
4. El QR debe contener `http://<IP-LAN>:3010/Esculturas/<id>/<token>`, nunca `localhost`.
