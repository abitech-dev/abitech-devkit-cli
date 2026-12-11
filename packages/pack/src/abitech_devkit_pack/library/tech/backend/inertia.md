---
paths:
  - "resources/js/{Pages,pages}/**"
  - "resources/js/{Layouts,layouts}/**"
  - "resources/js/{app,ssr,inertia}.{js,ts}"
  - "resources/views/app.blade.php"
  - "routes/web.php"
  - "**/HandleInertiaRequests.php"
---

# Inertia (puente Laravel ↔ Vue)

DIRECTIVA: Inertia solo renderiza la vista y navega; los datos operativos
viajan por endpoints JSON que cualquier cliente (web, móvil, escritorio)
puede reutilizar.

## Tabla anti-vanilla

| Prohibido                            | Usar                                |
| ------------------------------------ | ----------------------------------- |
| Blade o HTML manual en vistas        | `Inertia::render()`                 |
| Datos de tabla/operativos como props | endpoint JSON y el cliente HTTP del proyecto |
| `window.location`, `<a>` interno     | `<Link>` / `router.visit()`         |
| URLs quemadas en el frontend         | `route()` de Ziggy                  |
| Store cliente con datos del servidor | `usePage().props` / `share()`       |
| `location.reload()`                  | `router.reload({ only: [...] })`    |
| Polling con `setInterval`            | `usePoll()` (Inertia 2)             |
| `document.title` manual              | `<Head title="...">`                |
| Flash por query params               | JSON `{ message }` + toasts         |
| `return back()` en un endpoint JSON  | `{ message }` o 422 por campo       |

## Reglas

1. **La página es solo el shell.** `Inertia::render()` con props de
   contexto mínimas (usuario, permisos, configuración), o ninguna si el
   proyecto sirve todo por API; las costosas con
   `Inertia::defer()` u `optional()`.
   - `Partials/` va excluido del glob de `resolve` en `app.ts` y en
     `ssr.ts`
     (`import.meta.glob(['./Pages/**/*.vue', '!./Pages/**/Partials/**'])`).
     Sin eso quedan registrados como páginas resolubles por nombre.
2. **Endpoints agnósticos del cliente.** La misma ruta debe poder servir
   a una app nativa (Sanctum) sin duplicar lógica.
3. **Navegación.** Refrescos parciales con `only`/`except`, y
   `preserveScroll`/`preserveState` decididos en cada visita.
   - Los enlaces del menú y los listados frecuentes llevan
     `<Link prefetch>`, que trae la página y su código al pasar el
     puntero; el clic abre sin espera. `cache-for` acota cuánto vale.
   - Ninguna ruta GET escribe, porque la precarga la dispararía sin
     clic. Una visita que escribe vacía lo precargado con
     `router.flushAll()` en el evento `finish`.
   - El root precarga la pantalla pedida junto al arranque:
     `@vite([..., "resources/js/Pages/{$page['component']}.vue"])`. Sin
     ella, su chunk espera a que `app` lo resuelva.
4. **SEO, si hay páginas públicas.** `title` único y meta description por
   página, plantilla en `createInertiaApp({ title })`, un `h1`, Open
   Graph y canonical. Contenido indexable exige SSR. `301` en
   redirecciones permanentes y `404` real, nunca soft-404.
5. **SSR, si se compila.** Si no se compila, `INERTIA_SSR_ENABLED=false`.
   Un bundle viejo en `bootstrap/ssr` hace esperar cada visita a un
   servidor apagado.
   - `window`, `document` y `localStorage` solo dentro de `onMounted`;
     librerías del navegador por import dinámico.
   - Sin estado de usuario en singletons de módulo: se filtra entre
     peticiones.
   - Primer render estable, sin aleatorios ni hora local; IDs de
     accesibilidad con `useId()`.
   - `<Teleport>` con `:disabled="!isMounted"`, porque el SSR no emite lo
     teletransportado. Cliente con `createSSRApp`, que hidrata.
