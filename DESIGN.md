---
name: Bienal del Chaco
description: Sistema de gestión, archivo y votación de la Bienal Internacional de Escultura del Chaco.
colors:
  paper: "#ffffff"
  ink: "#0a0a0a"
  ink-soft: "#737373"
  line: "#e5e5e5"
  action: "#3b82f6"
  action-deep: "#2563eb"
  focus: "#93c5fd"
  ceremonial-violet: "#a855f7"
  ceremonial-pink: "#ec4899"
  alert: "#ef4444"
  gold: "#ffd700"
  admin-primary: "#171717"
  rail: "#fafafa"
typography:
  display:
    fontFamily: "Libre Baskerville, Georgia, serif"
    fontSize: "3.75rem"
    fontWeight: 700
    lineHeight: 1.1
  headline:
    fontFamily: "Libre Baskerville, Georgia, serif"
    fontSize: "2.25rem"
    fontWeight: 700
    lineHeight: 1.2
  title:
    fontFamily: "Inter, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 700
    lineHeight: 1.3
  body:
    fontFamily: "Inter, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Inter, ui-sans-serif, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 500
    lineHeight: 1.4
rounded:
  sm: "4px"
  md: "6px"
  lg: "8px"
  xl: "12px"
  full: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
  2xl: "48px"
  3xl: "64px"
components:
  nav-public:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    height: "56px"
    padding: "16px 32px"
  button-public:
    backgroundColor: "{colors.action}"
    textColor: "{colors.paper}"
    rounded: "{rounded.lg}"
    padding: "8px 16px"
  button-public-hover:
    backgroundColor: "{colors.action-deep}"
  button-admin:
    backgroundColor: "{colors.admin-primary}"
    textColor: "{colors.paper}"
    rounded: "{rounded.md}"
    padding: "8px 16px"
  input-search:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.lg}"
    padding: "8px 40px"
  card-work:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.lg}"
    padding: "0"
---

# Design System: Bienal del Chaco

## Overview

**Creative North Star: "El Museo al Aire Libre"**

El sitio se comporta como el predio: la obra y la fotografía ocupan el espacio, y la interfaz se retira a un blanco de galería. La portada encadena secciones a pantalla completa —modelo 3D, carrusel, texto memorial en negro, afiches históricos, parallax del museo— y deja que el contenido cargue el peso visual. El chrome es deliberadamente delgado: barra blanca superior, líneas de 1px, un solo azul cuando hay que actuar.

El registro público es expresivo en dosis puntuales: el degradé azul→violeta→rosa aparece únicamente en el título de portada y el menú dibuja su trazo al pasar el cursor. El resto es sobrio. El panel administrativo abandona esa expresividad y se vuelve monocromo, denso y predecible, porque ahí la tarea es operar datos, no recorrer el museo.

La marca institucional manda. El logo oficial se usa blanco sobre transparente y se invierte por CSS en superficies claras; no se recolorea a mano. Los afiches 1988–2024 y las fotos del predio son evidencia, no decoración: se muestran completos, sin recortes que inventen una composición que no existe.

**Key Characteristics:**
- Fotografía y obra primero; el chrome retrocede.
- Blanco de galería, negro memorial y un único azul de acción.
- Serif editorial para títulos; sans para tareas y datos.
- Bordes hairline; sombra solo cuando comunica estado o elevación real.
- Dos registros: público expresivo, admin monocromo.

## Colors

Paleta de museo: papel blanco, tinta casi negra y un azul franco que solo aparece cuando hay una acción posible.

### Primary
- **Azul de Acción** (#3b82f6): botones de envío, enlaces de tarea y anillo de foco. Es el único color saturado estable del sistema.
- **Azul Profundo** (#2563eb): estado hover de botones y enlaces.
- **Azul de Foco** (#93c5fd): anillo de 2px en inputs de búsqueda.

### Secondary
- **Violeta Ceremonial** (#a855f7) y **Rosa Ceremonial** (#ec4899): tramo medio y final del degradé de portada. No tienen otro uso.
- **Rojo de Alerta** (#ef4444): errores de formulario, botón de reintento y mensajes de fallo.
- **Oro de Puntaje** (#ffd700): estrellas seleccionadas del rating. El resto de las estrellas usa gris claro.

### Neutral
- **Papel de Galería** (#ffffff): fondo público, tarjetas, barra de navegación y modales.
- **Tinta** (#0a0a0a): texto principal y botón primario del admin.
- **Gris de Archivo** (#737373): metadatos, descripciones secundarias y texto auxiliar.
- **Línea Hairline** (#e5e5e5): bordes de tarjetas, inputs, tablas y separadores.
- **Negro Memorial** (#000000): secciones editoriales de portada y ediciones, con overlay `black/50` sobre fotos.
- **Riel Admin** (#fafafa): fondo de la sidebar administrativa.

### Named Rules
**The One Blue Rule.** El azul se usa solo para acción, enlace o foco. Si no se puede hacer clic ni escribir ahí, no es azul. El dashboard admin conserva métricas en azul, verde y rojo como excepción legacy.

**The Ceremonial Gradient Rule.** El degradé azul→violeta→rosa existe únicamente en el título de la portada. Nunca en botones, tarjetas, admin ni texto secundario.

**The Gallery Paper Rule.** El fondo por defecto es blanco puro, no gris. La separación se logra con líneas de 1px, no con capas de color.

## Typography

**Display Font:** Libre Baskerville (con Georgia, serif)
**Body Font:** Inter (con ui-sans-serif, system-ui, sans-serif)

**Character:** Una serif de inscripción para lo que merece memorial, y una sans de señalética para todo lo que se usa. El contraste no es decorativo: separa archivo de herramienta.

### Hierarchy
- **Display** (700, 3.75rem/1.1): hero de ediciones y el par de títulos apilados de portada. Un solo bloque display por pantalla.
- **Headline** (700, 2.25rem/1.2): títulos de sección y nombre de edición.
- **Title** (700, 1.25rem/1.3): nombre de obra y autor; en tarjetas chicas baja a 0.875rem manteniendo el peso.
- **Body** (400, 1rem/1.5): descripciones, biografías y texto corrido. Límite de 70ch en bloques largos.
- **Label** (500, 0.875rem/1.4): técnica, país, fechas y metadatos. `uppercase tracking-widest` solo cuando el texto ya es una declaración completa.

### Named Rules
**The Plinth Rule.** Libre Baskerville solo aparece en títulos editoriales y texto de archivo. Nunca en botones, inputs, tablas, sidebar ni mensajes de error.

## Layout

El sitio público es mobile-first y trabaja en secciones full-bleed: `min-h-screen`, scroll snap y contenedores `mx-auto` con `px-4`. La grilla de obras va de 1 columna en móvil a 2 en tablet y 3 en escritorio, con tarjetas de hasta 450px centradas en su celda. El carrusel ocupa el ancho completo y se limita en alto, no en ancho.

El panel administrativo usa un layout fijo: sidebar de 16rem, header de 64px con breadcrumb y contenido con padding izquierdo. En móvil la sidebar colapsa a un sheet; el contenido conserva el header y el breadcrumb.

Los breakpoints son los de Tailwind: 640px, 768px, 1024px y 1280px. El ritmo espacial usa 4, 8, 16, 24, 32, 48 y 64px; los grupos internos van de 4 a 16px y la separación entre bloques de 24 a 64px.

## Elevation & Depth

Sistema plano. La profundidad se comunica con bordes de 1px y, cuando hace falta, con una sombra funcional de offset y blur suave. La barra superior lleva `shadow-lg` permanente; el resto solo responde a hover o modal. No hay halos de color ni sombras ambientales decorativas.

### Shadow Vocabulary
- **Barra superior** (`box-shadow: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1)`): separación permanente de la nav; no es sticky.
- **Tarjeta en hover** (`box-shadow: 0 20px 25px -5px rgb(0 0 0 / 0.1), 0 8px 10px -6px rgb(0 0 0 / 0.1)`): elevación de obra/autor al pasar el cursor.
- **Modal** (`box-shadow: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1)`): diálogo centrado sobre overlay negro al 50–80%.

### Named Rules
**The Flat-By-Default Rule.** Una superficie en reposo es plana, salvo la barra superior. La sombra aparece solo por función (barra, hover de tarjeta, modal), nunca para "destacar" una sección.

## Shapes

El sistema usa esquinas suaves de 8px como valor por defecto para tarjetas, inputs y botones públicos. Los botones de shadcn en el admin usan 6px; la tarjeta de login usa 12px y los diálogos shadcn 8px. Los círculos completos (`9999px`) se reservan para controles icónicos, dots de carrusel y avatares.

Los bordes son hairline de 1px en `line`. Una tarjeta en reposo no combina borde y sombra fuerte: elige uno. Las imágenes dentro de tarjetas van a sangre, sin radio interno, para que el marco sea el único borde. El mapa y los modales sí recortan la imagen con radio.

## Components

### Buttons
- **Shape:** 8px en acciones públicas; 6px en el sistema shadcn del admin.
- **Primary (público):** fondo `action`, texto blanco, `8px 16px`, hover `action-deep`, active `scale-95`.
- **Primary (admin):** fondo `admin-primary`, texto blanco, altura 36px, padding `8px 16px`, hover al 90% de opacidad.
- **Secondary / Ghost / Outline:** fondo transparente o `secondary`, borde `line`, hover `accent`. Nunca compiten con la acción azul.
- **Hover / Focus:** transición de color de 150ms; foco visible con anillo de 1–2px.

### Cards / Containers
- **Corner Style:** 8px (obras, autores y diálogos), 12px (login).
- **Background:** blanco; las secciones editoriales invierten a negro.
- **Shadow Strategy:** plana en reposo; `hover:shadow-xl` con `-translate-y-1` en obras, `hover:shadow-lg` en autores.
- **Border:** `1px solid line`.
- **Internal Padding:** 12px en tarjeta de obra; 16–24px en tarjeta de autor y contenedores de formulario.

### Inputs / Fields
- **Style:** fondo blanco, borde de 1px `line`, radio 8px en búsqueda y 4px en login; texto `ink`, placeholder `ink-soft`.
- **Focus:** búsqueda con anillo de 2px `focus` y borde transparente; el resto usa el foco nativo del navegador.
- **Error / Disabled:** texto `alert` debajo del campo; disabled con opacidad al 50% o fondo gris.

### Navigation
- **Public:** barra blanca de 56px, logo a la izquierda, "Menú" centrado, `shadow-lg`, se oculta al bajar y reaparece al subir. El menú abierto es una capa blanca a pantalla completa con trazo SVG animado al hover.
- **Admin:** sidebar `rail` con grupos, íconos Lucide de 16px y etiquetas de 14px; el ítem activo usa `accent` y texto `foreground`. Header con breadcrumb y trigger de sidebar.

### QR Panel (signature)
Panel blanco con QR negro de hasta 400px, ampliable a pantalla completa como diálogo. Se regenera cada 50 segundos; el texto auxiliar es `label` en gris y el error, `alert`. El QR nunca se decora: contraste máximo para que la cámara lo lea de pie.

### Rating (signature)
Cinco estrellas de 32px; seleccionadas en `gold`, vacías en gris claro. Puede funcionar como display o como botón de voto, con hover azul solo cuando es accionable.

## Do's and Don'ts

### Do:
- **Do** usar blanco puro como lienzo por defecto y separar con líneas de 1px.
- **Do** reservar el azul para acciones, enlaces y foco.
- **Do** limitar el degradé ceremonial al título de la portada.
- **Do** usar 8px de radio en tarjetas, inputs y botones públicos.
- **Do** mostrar fotos y afiches completos, con scrim oscuro cuando lleven texto encima.
- **Do** usar Libre Baskerville solo en títulos editoriales y de archivo.
- **Do** mantener el admin monocromo y denso.
- **Do** usar el logo blanco con `invert` en superficies claras.

### Don't:
- **Don't** usar el degradé en botones, tarjetas, admin o texto secundario.
- **Don't** sumar acentos fuera de azul, degradé ceremonial, alerta y oro de puntaje.
- **Don't** usar `blue-500` como texto chico sobre blanco: da ~3.7:1. Para enlaces de texto, subir a `blue-600` o más.- **Don't** usar azul en métricas o decoración; el dashboard admin conserva métricas en azul/verde/rojo como excepción legacy.
- **Don't** usar emoji como ícono; la lupa de búsqueda existente es deuda, no precedente.
- **Don't** anidar tarjetas dentro de tarjetas.
- **Don't** usar sombra como decoración ni como sustituto del borde.
- **Don't** poner serif en controles, tablas o sidebar.
- **Don't** usar emoji como ícono; los íconos se dibujan en SVG.
- **Don't** recolorear el logo a mano ni crear variantes no oficiales.