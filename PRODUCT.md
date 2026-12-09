# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Visitantes del público general:** recorren el predio de la Bienal con el celular en mano, escanean el QR de una obra y votan; también consultan el catálogo de escultores, obras y ediciones antes o después del evento.
- **Administradores de la organización:** gestionan ediciones, escultores, obras, imágenes, contactos, usuarios y estadísticas desde un panel web.
- **Operadores de QR (`visualizadorQR`):** mantienen visible y renovado el código QR de cada obra física para que el público vote.

## Product Purpose

Sistema de gestión integral de la Bienal Internacional de Escultura del Chaco. Centraliza la administración de ediciones, escultores y obras, y habilita la votación del público mediante QR dinámico atado a la presencia física frente a la escultura. El éxito es que el sistema opere en la Bienal real, con público y contenido verdaderos.

## Positioning

La votación presencial antifraude: cada obra física expone un QR con token firmado que expira y rota, de modo que un voto solo es válido frente a la obra. A esto se suman la visualización 3D de esculturas en el navegador y un archivo navegable de ediciones históricas de la Bienal.

## Operating Context

- Evento cultural al aire libre en Resistencia, Chaco; el público vota de pie frente a la obra, desde un celular, en español.
- La conectividad móvil en el predio puede ser variable; la interfaz pública debe tolerar esperas y reconexiones.
- La administración ocurre en escritorio, en un panel separado del sitio público.
- El backend aplica migraciones y datos semilla al arrancar en desarrollo o con `RUN_MIGRATIONS`/`RUN_SEEDS`; en producción quedan apagados por defecto.
- Despliegue en Azure Container Apps con Azure Database for MySQL; el pipeline CI/CD publica imágenes en GHCR y despliega con OIDC.

## Capabilities and Constraints

- CRUD de eventos/ediciones, autores, obras, imágenes, contactos y usuarios.
- Votación con QR dinámico: token JWT propio, expiración de ~1 minuto y regeneración automática en el cliente.
- Roles: `admin` (gestión total), `visualizadorQR` (emisión de QR), `votante` (voto propio). El registro público siempre crea `votante`.
- Visualización 3D con Google Model Viewer sobre archivos GLB.
- Catálogo público paginado, fichas de obra y autor, carrusel y archivo de ediciones.
- Panel administrativo con tablas, filtros, modales y estadísticas.
- Stack: Next.js 14 (App Router, Server Actions), Tailwind CSS, shadcn/ui; FastAPI, SQLAlchemy, MySQL 8; Cloudinary para imágenes; JWT para sesión y QR.
- Idioma de producto: español (es-AR). El código y los nombres técnicos están en inglés/español mixto.
- Destino de despliegue definido: Azure Container Apps (frontend y backend) y Azure Database for MySQL – Flexible Server.

## Brand Commitments

- La identidad oficial de la Bienal Internacional de Escultura del Chaco es vinculante: nombre del evento, logo (`frontend/public/logo-header.png`, blanco sobre transparente que se invierte por CSS en fondos claros), paleta institucional y vínculo con la Fundación Urunday y el Gobierno de la Provincia del Chaco.
- El contenido histórico y la atribución institucional deben mantenerse fieles; no se inventan ediciones, artistas ni obras reales.

## Evidence on Hand

- Archivo de afiches de ediciones 1988–2024 en `frontend/public/ediciones/` (WebP).
- Fotografías del predio y del museo de esculturas en `frontend/public/photos/` y `frontend/public/parque2DeFebrero/`.
- Modelos 3D de demostración en `frontend/public/modelos3D/` (GLB) y afiche SVG.
- Datos semilla en `backend/app/seeds/data/` (autores, obras, eventos, votos, imágenes): son sintéticos de demostración; no deben presentarse como hechos verificados ni usarse como prueba de prensa o testimonios.
- Documentación del trabajo en `Grupo10_TPI_Documentacion.pdf` y `README.md`.
- No hay testimonios, clientes, métricas de uso ni acuerdos de prensa verificados en el repositorio.

## Product Principles

1. La votación presencial antifraude es el núcleo; ninguna decisión puede debilitar la garantía de que el voto ocurre frente a la obra.
2. El sistema debe operar de verdad en el evento: móvil primero, tolerante a conectividad variable y con contenido real.
3. La identidad oficial de la Bienal y su vínculo institucional se preservan en toda superficie pública.
4. La organización debe poder operar el evento sin asistencia técnica permanente.
5. El archivo histórico es parte del valor del producto; el contenido no verificado se marca o se omite.
