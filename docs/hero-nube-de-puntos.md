# Hero de portada — Nube de puntos (spec y cierre)

Fecha: 2026-12-08
Estado: **implementado y verificado** en `/` (Next.js dev, puerto 3000).
Reemplaza la propuesta anterior de "vitrina editorial con foto" y la de ASCII/plano:
la dirección aprobada fue arte generado con código, sin fotos, a pantalla completa.

## Intención

Que el primer viewport de la portada se sienta como el museo al aire libre de la
Bienal sin recurrir a fotografía: una escultura de material digital que ocupa la
pantalla, cambia de forma sola y deja el título como única voz de la marca.

## Qué se implementó

### Composición

- Hero full-bleed de `calc(100vh - 56px)` (descuenta la barra de navegación de
  56px), fondo negro, `snap-start`, `overflow-hidden`.
- Único contenido textual: el título existente "Bienal del / Chaco" (Libre
  Baskerville, degradé ceremonial azul→violeta→rosa, "Chaco" en itálica) y la
  línea "Edición {año}" (serif, `white/70`).
- Sin CTAs, sin tagline, sin eyebrow, sin placa, sin controles visibles.
- Alineación: izquierda, centrado vertical en desktop; arriba a la izquierda en
  móvil, con el arte debajo.
- Scrim: degradé horizontal en desktop (negro 92% a la izquierda → transparente
  al 80%); degradé vertical en móvil para sostener el título.

### Arte (canvas 2D)

- ~5.300 puntos en desktop (92×58), ~2.400 en móvil (64×38), en 3 capas de
  profundidad con blend aditivo.
- Cuatro vistas paramétricas de la misma "materia": Vasija, Columna, Nudo,
  Onda. Cada vista se centra y normaliza al mismo volumen; el morph interpola
  las mismas coordenadas `(u,v)`.
- Ciclo: 5,6 s de reposo + 1,8 s de morph con easing suave.
- Cámara: rotación continua 0,22 rad/s, inclinación fija y paralaje con el
  puntero (lerp 0.06, solo `pointer: fine`).
- Nitidez: `devicePixelRatio` limitado a 2; pausa con `visibilitychange`;
  `prefers-reduced-motion` deja una vista fija, sin morph ni rotación.

### Archivos

- `frontend/src/components/HeroSculpture.tsx` (nuevo): canvas, geometría,
  morph, cámara.
- `frontend/src/app/HomeClient.tsx`: solo la primera sección; el resto de la
  portada quedó intacto.
- Revertidos a su estado original: `frontend/src/app/globals.css`,
  `frontend/src/components/Model.js`,
  `frontend/src/components/skeletons/ContentSkeletons.tsx` (el `model-viewer`
  ya no se usa en la portada; sigue en las fichas de obra).

## Decisiones

1. **Sin fotos ni assets nuevos.** Todo el arte es geometría generada en el
   navegador; cero peso de descarga.
2. **El título se conserva.** Se mantiene el lockup y el degradé existentes; no
   se reescribió copy.
3. **El 3D sale del hero.** La nube de puntos reemplaza al GLB de 939 KB en la
   portada; el modelo interactivo sigue disponible en las fichas.
4. **Se descartaron las otras dos propuestas** (ASCII y plano técnico) y sus
   mocks. `.impeccable/mocks/` queda como referencia local sin versionar.

## Verificación

- Render real revisado: 1440×900 (vista 1), 1440×900 a los 7,8 s (morph a
  vista 2) y 390×844.
- `npx tsc --noEmit`: sin errores.
- `npm run lint`: sin warnings.
- Portada responde 200 con el backend local en `:8000`.

## Límites conocidos

- Sin control de pausa visible: el morph automático se apaga solo con
  `prefers-reduced-motion`.
- Costo de CPU proporcional a la cantidad de puntos; en gama baja reducir
  `cols`/`rows` en `rebuild()`.
- El arte es decorativo (`aria-hidden`); la información accesible es el `h1` y
  la edición.

## Pendientes (fuera de esta entrega)

- Commit atómico de `HeroSculpture.tsx` + `HomeClient.tsx` (espera aprobación).
- Limpieza de residuos sin versionar: `.impeccable/`, `frontend/probe-hero.mjs`.
