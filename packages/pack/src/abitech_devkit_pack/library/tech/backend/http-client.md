---
paths:
  - "resources/js/**"
  - "src/**/*.{js,ts,jsx,tsx,vue,svelte}"
---

# Cliente HTTP — canal único de datos

DIRECTIVA: Inertia (o el router) solo renderiza; todo dato y toda
mutación viajan por una instancia HTTP única, para que cualquier cliente
(web, PWA, nativo) reuse los mismos endpoints.

## Tabla anti-vanilla

| Prohibido                                | Usar                        |
| ---------------------------------------- | --------------------------- |
| `import axios` en una vista              | `import { api }` del módulo |
| URL interpolada a mano                   | `route()` de Ziggy          |
| `error.response.status` en un componente | error normalizado           |
| Toast para un 422                        | errores por campo           |
| Petición sin cancelar al desmontar       | `AbortController`           |

## Reglas

1. **Instancia única** en un módulo (`lib/http/client.ts`). Prohibido
   importar axios fuera. `baseURL: '/api/v1'`, `withCredentials`,
   `Accept: application/json` y `X-Requested-With: XMLHttpRequest`:
   `expectsJson()` decide con ellas si un no autenticado recibe 401 JSON
   o 302 a `/login`.

2. **Autenticación.** Web y PWA: cookie de sesión; `XSRF-TOKEN` se
   reenvía como `X-XSRF-TOKEN` (double-submit cookie). Nativa: `Bearer`
   desde el almacén seguro de la plataforma, sin cabecera CSRF.

3. **Un solo mapeo.** Todo fallo se normaliza a
   `{ estado, codigo, mensaje, errores, esReintentable }` antes de llegar
   al llamador. Un componente nunca inspecciona el status.

4. **Política por código.**
   - `401` — redirigir al login conservando la ruta. Nunca toast. En una
     cola offline se retiene hasta volver a autenticar y no borra nada.
   - `403` — toast, sin reintento.
   - `404` — lo resuelve la pantalla con su estado vacío.
   - `409` / `412` — vía de conflicto; jamás se descartan en silencio.
   - `422` — vuelven al formulario, por campo, sin toast.
   - `429` / `503` — respetar `Retry-After`.
   - `5xx` — toast genérico; nunca exponer la traza.

5. **Reintentos** solo en red, 408, 425, 429 y 5xx, y solo en métodos
   idempotentes o POST con `Idempotency-Key`. Backoff con jitter: sin él,
   todos los clientes recuperan cobertura a la vez.

6. **Cancelación.** `AbortController` abortado en `onUnmounted`.
   `CanceledError` se ignora. Búsquedas con debounce; prohibido pintar la
   respuesta de una petición obsoleta.

7. **Caché de lecturas** (stale-while-revalidate). Volver a una pantalla
   ya vista la pinta al instante con lo guardado y la pone al día en
   segundo plano, sin hueso.
   - Clave por URL y parámetros; peticiones iguales en vuelo se unen.
   - Toda mutación invalida o actualiza las claves que toca.
   - Vive en memoria y se vacía al cerrar sesión o cambiar de persona.
     Persistir solo lo que el proyecto declara para trabajar sin red.
   - El servidor responde `ETag` y `304` para revalidar barato.
