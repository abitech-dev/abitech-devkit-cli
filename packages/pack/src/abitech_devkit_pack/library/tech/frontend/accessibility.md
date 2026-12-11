---
paths:
  - "**/*.astro"
  - "**/*.vue"
  - "**/*.tsx"
  - "**/*.jsx"
  - "**/*.blade.php"
  - "resources/views/**"
---

# Accesibilidad — WCAG 2.2 AA

DIRECTIVA: accesibilidad es usabilidad. WCAG 2.2 AA como mínimo, en
ambos temas.

## Estándares de referencia

- WCAG 2.2 nivel AA · WAI-ARIA 1.2 · *ARIA Authoring Practices Guide*
  (APG), patrones *Disclosure* y *Landmark Regions*
- HTML Living Standard, elementos de sección

## Tabla anti-vanilla

| Prohibido                       | Usar                           |
| ------------------------------- | ------------------------------ |
| Estado indicado solo por color  | color **más** texto o icono    |
| `<div @click>`                  | `<button type="button">`       |
| `outline: none`                 | `focus-visible` con contorno   |
| Icono solo, sin etiqueta        | `aria-label` en el control     |
| Error suelto en la página       | `aria-describedby` en el input |
| Varias regiones `aria-live`     | una por tipo de anuncio; dos se pisan |
| `<div>` como cabecera, menú o contenido | `<header>`, `<nav>`, `<main>`, `<article>`, `<aside>`, `<footer>` |
| Varios `<h1>` o niveles saltados | un `<h1>` por página y `h2`–`h6` en orden |
| `role="menu"` en la navegación del sitio | botón de divulgación con una lista de enlaces |
| `aria-label` distinto del texto visible | nombre accesible que empieza con el texto visible |

## Reglas

1. **Contraste** 4.5:1 en texto y 3:1 en componentes, en **ambos**
   temas. Token nuevo o reasignado: recalcular contra cada superficie
   antes de darlo por bueno.
2. **Foco visible** de 2 px con separación; tras una acción vuelve a un
   lugar previsible.
3. **Objetivo táctil.** Mínimo 24×24 px (WCAG 2.5.8) y 44×44 px donde
   se usa con guantes o de pie (WCAG 2.5.5, Apple HIG); el proyecto dice
   dónde.
4. **Formularios.** `<label>` asociado siempre; el error va con
   `aria-describedby` y `aria-invalid`, y dice qué corregir.
5. **Carga.** Contenedor con `aria-busy`; los esqueletos son
   `aria-hidden`.
6. **`prefers-reduced-motion`** desactiva lo no esencial.
7. **Regiones.**
   - Todo el contenido vive dentro de una región (axe `region`). Un
     solo `<main>`, destino del enlace «Saltar al contenido».
   - Dos `<nav>` en la página se distinguen con `aria-label`
     («Principal», «Pie de página»).
   - Una pieza que se entiende sola (entrada, proyecto, curso) es un
     `<article>`.
8. **Títulos.** El `<h1>` nombra el tema de la página, no el sitio ni el
   logo. El nivel sigue la estructura; el tamaño lo da la clase.
9. **Menú desplegable.** Patrón *Disclosure* de APG.
   - `<button type="button">` con `aria-expanded` y `aria-controls` que
     apunta al `id` de la lista.
   - Escape lo cierra y devuelve el foco al botón. No atrapa el foco,
     porque no es un modal.
   - Dentro de una ventana, Escape cierra solo la capa de arriba; la
     ventana no oye esa tecla.
10. **Nombre accesible.** Incluye el texto visible, al inicio (WCAG
    2.5.3), para que el control por voz lo encuentre.
    - Mal: `<a aria-label="Ver mi perfil profesional">LinkedIn</a>`.
    - Bien: `<a aria-label="LinkedIn (abre otra pestaña)">LinkedIn</a>`.
