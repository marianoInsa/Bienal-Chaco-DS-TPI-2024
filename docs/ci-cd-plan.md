# Plan de Alto Nivel: CI/CD, Contenerización (GHCR) y Despliegue en Azure

Este documento especifica la arquitectura y hoja de ruta técnica para implementar **CI/CD**, pruebas automatizadas, análisis estático (**Semgrep**), publicación en **GitHub Container Registry (GHCR)** y despliegue continuo en **Microsoft Azure** para el monorepo **Bienal Internacional de Escultura del Chaco** (`<owner>/<repo>`):

- **Backend** ([backend/requirements.txt](../backend/requirements.txt)): Python 3.12, FastAPI 0.114, SQLAlchemy 2.0, PyMySQL, JWT (`python-jose`), `passlib`/`bcrypt`, Cloudinary y MySQL 8.
- **Frontend** ([frontend/package.json](../frontend/package.json)): Next.js 14.2.12 (App Router y Server Actions), React 18, TypeScript 5, NextAuth v4, Tailwind CSS y Playwright 1.65.2.

**Objetivos:**
1. Automatizar calidad, seguridad y pruebas en cada Pull Request y `push` a `main` mediante **GitHub Actions**.
2. Cubrir **4 niveles de testing**: unitarios, integración, regresión y E2E.
3. Incorporar análisis estático (**SAST**) con **Semgrep** y exportación SARIF a GitHub Code Scanning.
4. Contenerizar `backend` y `frontend` para producción y publicarlos con tags inmutables en **GHCR**.
5. Desplegar de forma trazable en **Azure Container Apps** con **Azure Database for MySQL – Flexible Server**, rollback automático y verificación post-deploy.

> **Cómo usar este documento:** Hoja de ruta dividida en **6 fases (Fase 0 a Fase 5)**. Ninguna fase cierra sin cumplir su *Gate de verificación* ni resolver sus decisiones en la matriz final (`D-01` a `D-13`).

---

## Resumen del Estado Actual (Baseline Técnico)

- **CI/CD y testing:** No existe `.github/workflows/`. El backend cuenta solo con 2 suites `unittest` sin base de datos ([test_auth_roles.py](../backend/tests/test_auth_roles.py), [test_qr_security.py](../backend/tests/test_qr_security.py)) y sin `pytest` en [requirements.txt](../backend/requirements.txt). El frontend carece de tests unitarios. No hay suite de regresión contra MySQL 8. Existen 3 specs E2E en `../frontend/e2e/` (`auth.spec.ts`, `vote.spec.ts`, `qr-mobile.spec.ts`), pero [playwright.config.ts](../frontend/playwright.config.ts) fija `channel: "chrome"`.
- **Contenerización ausente:** Solo existen manifiestos heredados ([backend/render.yaml](../backend/render.yaml), [frontend/render.yaml](../frontend/render.yaml)); faltan `Dockerfile`, `.dockerignore` y `docker-compose.ci.yml`. [next.config.mjs](../frontend/next.config.mjs) no habilita `output: "standalone"`. Existen residuos sin uso productivo ([backend/app/package.json](../backend/app/package.json), [package-lock.json](../package-lock.json)).
- **Acoplamientos para CI y Azure:**
  - [main.py](../backend/app/main.py) tiene `CORS` fijo a `localhost` y carece de `GET /health` que valide conectividad real con MySQL (`SELECT 1`).
  - [db.py](../backend/app/config/db.py) no configura TLS/SSL ni `pool_pre_ping` (requerido para Azure Database for MySQL – Flexible Server con `require_secure_transport=ON`).
  - [services.py](../backend/app/config/services.py) falla al importar si faltan `CLOUDINARY_*`, exigiendo valores dummy en jobs de CI sin subida de imágenes.
  - `lifespan` en [main.py](../backend/app/main.py) ejecuta [migrations.py](../backend/app/config/migrations.py) y [seedAll.py](../backend/app/seeds/seedAll.py) en cada arranque; los triggers SQL requieren `log_bin_trust_function_creators = 1` y [seedServices.py](../backend/app/seeds/seedServices.py) inserta usuarios semilla con claves débiles, riesgoso en producción y multi-réplica.
  - Las Server Actions de `frontend/src/app/` usan `NEXT_PUBLIC_API`, congelada por Next.js 14 en *build-time*; migrar a variable server-side runtime (`API_URL` con fallback) habilita imagen única entre entornos ([qrCode.tsx](../frontend/src/app/Esculturas/qrCode.tsx) ya hace fallback a `window.location.origin`).
- **Baseline de seguridad:** Las rutas de escritura/admin ya aplican JWT/RBAC (`require_admin`, `require_qr_viewer`, `get_current_user`) y el registro público fuerza `rol = "votante"` ([authController.py](../backend/app/controllers/authController.py), [votosRoutes.py](../backend/app/routes/votosRoutes.py)). Resta ejecutar contenedores sin `root`, desactivar seeds automáticos en producción y activar gate SAST.

---

## Visión General del Pipeline Objetivo

```mermaid
flowchart TD
    T["Trigger: PR o push a main"] --> S1A["Semgrep SAST (SARIF)"]
    T --> S1B["Frontend Lint, Typecheck, Build y Unit"]
    T --> S2A["Backend Unit Tests"]
    T --> S2B["Backend Integration y Regresión (MySQL 8.4)"]

    S1A --> S3["Build Docker Images + Compose CI + Playwright E2E y Regresión"]
    S1B --> S3
    S2A --> S3
    S2B --> S3

    S3 -->|"Solo en push a main o dispatch completo"| S4["Push a GHCR (sha-7 y latest)"]
    S4 --> S5["Deploy a Azure Container Apps (OIDC)"]
    S5 --> S6["Smoke Test HTTPS + Rollback automático"]
```

---

## Fases de Implementación

### Fase 0 — Preparación y Habilitadores del Código Base
- **Objetivo:** Desacoplar el código de suposiciones locales para compilar, testear y operar en contenedores y Azure.
- **Alcance:**
  - Agregar `GET /health` con ping MySQL (`SELECT 1`), parametrizar `CORS_ORIGINS`, habilitar TLS/SSL + `pool_pre_ping` en [db.py](../backend/app/config/db.py) y controlar migraciones/seeds mediante `RUN_MIGRATIONS` y `RUN_SEEDS`.
  - Habilitar `output: "standalone"` en [next.config.mjs](../frontend/next.config.mjs), leer `API_URL` en runtime en Server Actions (con fallback a `NEXT_PUBLIC_API`), ajustar [playwright.config.ts](../frontend/playwright.config.ts) para usar Chromium estándar en CI y limpiar residuos (`backend/app/package.json`, `render.yaml`).
- **Decisiones:** `D-01` (control de migraciones/seeds por entorno), `D-02` (`API_URL` runtime vs. `ARG` build-time), `D-03` (limpieza residual y lint/typecheck estricto).
- **Gate Fase 0:** `next lint`, `tsc --noEmit` y `next build` en verde; `GET /health` refleja el estado real de MySQL; arranque local sin regresiones.

### Fase 1 — Contenerización de Producción y Entorno Efímero de CI
- **Objetivo:** Generar imágenes productivas livianas sin privilegios `root` y un stack Compose reproducible para CI y local.
- **Alcance:**
  - Crear `Dockerfile` único multi-stage (`dev` y `prod`) no-root y `.dockerignore` en `backend/` (Python 3.12 slim) y `frontend/` (Node 20 alpine standalone, sin Nginx reverse proxy dado que Next.js ejecuta SSR/Server Actions).
  - Crear `docker-compose.ci.yml` (compatible con Docker y Podman usando imágenes `docker.io/...`) con `mysql:8.4` (`--log-bin-trust-function-creators=1`), `backend:ci` (`CLOUDINARY_*` dummy, `RUN_MIGRATIONS=true`, `RUN_SEEDS=true`) y `frontend:ci` (`API_URL` apuntando al servicio backend y `SECRET_KEY` compartido).
- **Decisiones:** `D-04` (multi-stage único `dev`/`prod` vs. archivos separados), `D-05` (comunicación directa Next.js → Backend HTTPS vía `API_URL` + `CORS_ORIGINS` vs. proxy adicional).
- **Gate Fase 1:** Imágenes `prod` construidas con `uid != 0` y sin secretos embebidos; `docker-compose.ci.yml` levanta saludable y sirve `/health`, `/obras`, `/` y `/Esculturas`.

### Fase 2 — Estrategia e Implementación de Testing (Unitario, Integración, Regresión y E2E)
- **Objetivo:** Garantizar cobertura determinista en 4 niveles antes de publicar cualquier imagen.
- **Alcance:**
  - **Unitarios:** migrar y ampliar `backend/tests/unit/` con `pytest` + `httpx` sin DB (`CLOUDINARY_*` dummy); añadir suite liviana en `frontend/` con `Vitest` (verificación JWT/middleware y lógica pura).
  - **Integración y Regresión:** `backend/tests/integration/` + marcador `regression` contra `mysql:8.4` efímero cubriendo migraciones `01..15`, triggers `updated_at`, doble corrida idempotente de seeds, CRUD, RBAC, flujo QR dinámico y recálculo de votos/puntaje.
  - **E2E:** ejecutar `frontend/e2e/` (`auth`, `vote`, `qr-mobile`) dentro del contenedor oficial `mcr.microsoft.com/playwright:v1.65.2-noble` (`--network host`, `--ipc=host`) contra `docker-compose.ci.yml`, subiendo reporte HTML y traces en fallo.
- **Decisiones:** `D-06` (`pytest` + `httpx` y `Vitest` vs. mantener `unittest` sin unitarios frontend), `D-07` (suite E2E/regresión completa en cada PR si dura < 5 min vs. smoke en PR y completa en `main`).
- **Gate Fase 2:** 4 niveles en verde contra el stack contenedorizado, 0% flakiness en 3 corridas consecutivas y prueba negativa validada con artefactos Playwright.

### Fase 3 — Análisis Estático (Semgrep SAST) y Workflow de CI en GitHub Actions
- **Objetivo:** Automatizar la compuerta de seguridad estática y los checks obligatorios de CI en `main`.
- **Alcance:**
  - Configurar Semgrep OSS (`semgrep/semgrep`) con `p/python`, `p/typescript`, `p/react`, `p/owasp-top-ten`, `p/secrets` y `p/dockerfile` (`--severity ERROR --error --sarif --metrics=off`), `.semgrepignore` y subida SARIF a GitHub Code Scanning (`security-events: write`).
  - Implementar `.github/workflows/ci-cd.yml` con `concurrency`, `paths-ignore` (`docs/**`, `**.md`) bajo `push:`, caché (`pip`, `npm`, `type=gha`), service container `mysql:8.4` en integración y Branch Protection en `main`.
- **Decisiones:** `D-08` (Semgrep OSS + SARIF bloqueante en `ERROR` vs. Semgrep AppSec Platform), `D-09` (workflow único condicional y diferir SCA/Trivy vs. workflows separados + Trivy en Fase 3).
- **Gate Fase 3:** PR real pasa todos los checks y reporta SARIF en GitHub Security; fallo intencional bloquea el merge y adjunta artefactos.

### Fase 4 — Publicación en GHCR e Infraestructura Base en Azure
- **Objetivo:** Publicar imágenes inmutables en GHCR y provisionar la infraestructura Azure vía IaC con autenticación OIDC.
- **Alcance:**
  - Job `publish-ghcr` en `main` (`packages: write` con `GITHUB_TOKEN`) publicando `ghcr.io/<owner>/bienal-backend` y `bienal-frontend` en minúsculas con tags `sha-<7>` y `latest`.
  - Plantilla `infra/main.bicep` provisionando Resource Group (`<resource-group>`), Log Analytics, **Azure Container Apps** (Consumption, `activeRevisionsMode: 'Single'`, `backend` con `external: true` + `CORS_ORIGINS` acotado al FQDN del `frontend`, probes `/health`), **Azure Database for MySQL – Flexible Server** (Burstable `Standard_B1ms`, base `utf8mb4`, `require_secure_transport=ON`, `log_bin_trust_function_creators=ON`, regla de firewall para servicios Azure) y User-Assigned Managed Identity con Federated Identity Credentials OIDC (`azure/login@v2`) para `main` y environment `Production`. Secretos en ACA Secrets (`DB_*`, `SECRET_KEY`, `SECRET_KEY_QR`, `CLOUDINARY_*`, `NEXTAUTH_SECRET`).
- **Decisiones:** `D-10` (ACA Consumption + Bicep + GHCR público vs. App Service / CLI / GHCR privado), `D-11` (Azure Database for MySQL – Flexible Server con TLS vs. mantener Aiven MySQL), `D-12` (ACA Secrets nativos y sizing inicial `brazilsouth`, `0.25 vCPU / 0.5 GiB`, `min=0..1 / max=2` vs. Key Vault).
- **Gate Fase 4:** Imágenes descargables por `sha-<7>` en GHCR, Bicep idempotente, login OIDC sin secretos estáticos y aplicación respondiendo HTTPS contra MySQL Flexible Server con TLS.

### Fase 5 — Despliegue Continuo (CD), Validación Post-Deploy y Operación
- **Objetivo:** Automatizar la entrega a producción tras superar todos los gates, validar en vivo y garantizar rollback inmediato.
- **Alcance:**
  - Job `deploy-azure` (`environment: Production`) en `push` a `main` y `workflow_dispatch` con input `image_tag` (`sha-*`) para redeploy/rollback sin re-correr CI; captura previa de imágenes, rollout con `az containerapp update` por tag `sha-<7>`, Smoke Test HTTPS (`GET /health`, `GET /obras?page=1`, `GET /`, `GET /Esculturas`, `GET /login`) y rollback automático en `if: failure()`. Migraciones/seeds iniciales ejecutados de forma controlada fuera del CD rutinario.
- **Decisiones:** `D-13` (entorno único `Production`, rollout por `sha-<7>` y rollback automático vs. `staging` + `production` / Blue-Green / rollback manual).
- **Gate Fase 5:** Merge en `main` completa CI → Semgrep → E2E → GHCR → Deploy Azure → Smoke Test en verde; simulacro de rollback a `sha-*` previo y restauración sin caída.

---

## Matriz Consolidada de Decisiones Pendientes

| ID | Fase | Decisión | Opción recomendada | Estado |
| :--- | :--- | :--- | :--- | :--- |
| D-01 | Fase 0 | Migraciones y seeds en producción | Flags `RUN_MIGRATIONS`/`RUN_SEEDS` desactivadas por defecto en prod | Resuelta (Opción A) |
| D-02 | Fase 0 | Resolución de URL de API en Next.js | `API_URL` runtime en Server Actions (con fallback a `NEXT_PUBLIC_API`) | Resuelta (Opción A) |
| D-03 | Fase 0 | Limpieza residual y lint/typecheck | Eliminar residuos y mantener `next lint` + `tsc` estrictos | Resuelta (Opción A) |
| D-04 | Fase 1 | Organización de Dockerfiles | Multi-stage único (`dev` y `prod`) no-root por servicio | Resuelta (Opción A) |
| D-05 | Fase 1 | Topología Frontend ↔ Backend | Comunicación directa Next.js → Backend HTTPS + `CORS_ORIGINS` acotado | Resuelta (Opción A) |
| D-06 | Fase 2 | Test runners (Backend / Frontend) | `pytest` + `httpx` en backend y `Vitest` en frontend | Resuelta (Opción A) |
| D-07 | Fase 2 | Cadencia de E2E y Regresión | Suite completa en cada PR a `main` (mientras dure < 5 min) | Resuelta (Opción A) |
| D-08 | Fase 3 | Modalidad y bloqueo Semgrep | Semgrep OSS + SARIF bloqueante en severidad `ERROR` | Resuelta (Opción A) |
| D-09 | Fase 3 | Organización CI y SCA/Trivy | Workflow único condicional; diferir Trivy a iteración posterior | Resuelta (Opción A) |
| D-10 | Fase 4 | Cómputo, IaC y visibilidad GHCR | Azure Container Apps (Consumption) + Bicep + GHCR público | Resuelta (Opción A) |
| D-11 | Fase 4 | Base de datos en producción | Azure Database for MySQL – Flexible Server (`Standard_B1ms`, TLS) | Resuelta (Opción A) |
| D-12 | Fase 4 | Secretos y sizing inicial Azure | ACA Secrets nativos; `brazilsouth`, `0.25 vCPU / 0.5 GiB` | Resuelta (Opción A) |
| D-13 | Fase 5 | Entornos, rollout y rollback | Entorno único `Production`, tag `sha-<7>` y rollback automático | Resuelta (Opción A) |
