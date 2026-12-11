---
paths:
  - "**/*.astro"
  - "**/*.vue"
  - "**/*.blade.php"
  - "**/*.tsx"
  - "**/*.jsx"
  - "resources/css/**"
  - "src/styles/**"
  - "src/*.css"
---

# Tailwind CSS 4

DIRECTIVA: la configuración vive en el CSS, no en JavaScript; las clases
y los valores por defecto de Tailwind 3 que cambiaron se escriben con su
nombre de la versión 4.

## Estándares de referencia

- Tailwind CSS v4 docs, *Upgrade guide*, *Theme variables* y
  *Functions and directives*

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `plugins: [...]` en JS | `@plugin "@tailwindcss/forms";` |
| `@layer components { .x {…} }` para una clase propia | `@utility x {…}`, que admite variantes |
| `theme('colors.x')` | `var(--color-x)` |
| `bg-opacity-50`, `text-opacity-*`, `border-opacity-*` | modificador de opacidad (`bg-black/50`) |
| `shadow-sm` | `shadow-xs` |
| `shadow` | `shadow-sm` |
| `rounded-sm` | `rounded-xs` |
| `rounded` | `rounded-sm` |
| `blur-sm`, `blur` | `blur-xs`, `blur-sm` |
| `outline-none` | `outline-hidden`, con contorno `focus-visible:` (`tech/accessibility`) |
| `ring` | `ring-3` |
| `flex-shrink-*`, `flex-grow-*`, `overflow-ellipsis` | `shrink-*`, `grow-*`, `text-ellipsis` |
| `bg-gradient-to-r` | `bg-linear-to-r` |
| `bg-[--marca]` para una variable CSS | `bg-(--marca)` |
| `!flex` | `flex!` |
| Color suelto (`bg-[#ff6b00]`, `text-[#333]`) | un token del `@theme` del proyecto |
| Ancho fijo en un contenedor (`w-[350px]`) | `max-w-*` y unidades relativas |
| `space-y-*` entre hermanos de un flex | `flex flex-col gap-*` |

## Reglas

1. **Alcance.** PDF y correos quedan fuera, porque llevan estilos en
   línea (`tech/blade`).
2. **Tema en CSS.** Colores, fuentes y radios se declaran como variables
   en `@theme`; cada `--color-<nombre>` genera `bg-<nombre>`,
   `text-<nombre>` y el resto. Archivos fuera del escaneo automático se
   suman con `@source`.
3. **Modo oscuro por clase** con una línea `@custom-variant dark (…)` en
   el CSS principal, como `(&:where(.dark, .dark *))`. Sin ella, `dark:`
   sigue a `prefers-color-scheme` y no al conmutador.
4. **`@apply` en un `<style>` de Vue** exige
   `@reference "<ruta al CSS principal>";` al inicio del bloque. Sin él,
   las clases y los tokens del proyecto no existen allí.
5. **Valores por defecto que cambiaron.**
   - `border` y `divide-*` toman `currentColor`, salvo que el CSS del
     proyecto conserve la capa de compatibilidad; sin ella se escribe el
     color (`border border-gray-200`).
   - `ring` mide 1 px y usa `currentColor`.
   - Un `<button>` usa `cursor: default`; se añade `cursor-pointer` si el
     diseño lo pide.
6. **Móvil primero.** Las clases sin prefijo son el móvil; `sm:` y `lg:`
   añaden. Al revés obliga a deshacer en cada corte.
7. **Orden de las clases.** Posición, caja, tipografía, color y estados;
   una lista desordenada esconde la clase que contradice a otra.
