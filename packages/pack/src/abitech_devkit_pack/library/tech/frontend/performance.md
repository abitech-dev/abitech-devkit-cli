---
paths:
  - "**/*.astro"
  - "**/*.vue"
  - "**/*.blade.php"
  - "astro.config.*"
  - "vite.config.*"
  - "lighthouserc.*"
---

# Rendimiento web (WPO)

DIRECTIVA: la página se diseña desde el celular y carga rápido y estable
en el de gama baja; manda el p75 de las personas reales.

## Estándares de referencia

- web.dev: *Web Vitals*, *Optimize LCP*, *Optimize INP*, *Optimize CLS*
- web.dev: *Fetch Priority API*, *Browser-level image lazy loading*,
  *Extract critical CSS*
- MDN: `font-display`

## Presupuesto de campo

| Métrica | Umbral «bueno» en el p75 |
| --- | --- |
| LCP | ≤ 2,5 s |
| INP | ≤ 200 ms |
| CLS | ≤ 0,1 |

- Se mide por separado en móvil y en escritorio, con CrUX o con la
  biblioteca `web-vitals` enviando a la analítica (`tech/analytics.md`).
- En laboratorio rige la fila «Rendimiento web» de `tech/testing.md`;
  allí TBT sustituye a INP, que necesita una interacción real.

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Maquetar en escritorio y encoger después | estilos base para móvil y `min-width` hacia arriba |
| JPEG o PNG servidos tal cual | AVIF con respaldo WebP y `srcset` por ancho |
| `<img>` sin `width` ni `height` | dimensiones intrínsecas en el HTML |
| Imagen LCP como fondo CSS o insertada por JS | `<img>` en el HTML inicial |
| La familia tipográfica completa | los pesos que usa el CSS, subconjunto del idioma, `woff2` |
| `preload` de todas las fuentes | `preload` solo de la principal |
| Hoja crítica enlazada que bloquea el render | CSS crítico pequeño en línea |
| Script de terceros síncrono en `<head>` | `defer`, o fuera si no paga su costo |

## Reglas

1. **Móvil primero.** Se diseña y se mide con el perfil móvil de
   Lighthouse (CPU ×4, red 4G lenta); el escritorio se agrega con
   breakpoints `min-width`.
2. **Imágenes.**
   - Toda imagen que no es la LCP va `lazy` y `decoding="async"`.
   - `srcset` y `sizes` con los anchos reales del diseño; nunca se sirve
     un archivo más ancho que el doble de su caja.
3. **Fuentes.**
   - Servidas desde el propio dominio en `woff2`, con los pesos que usa
     el CSS y el subconjunto del idioma (`latin` para español e inglés).
   - `font-display: swap` y una segunda `@font-face` de respaldo sobre
     una fuente local (`src: local("Arial")`) con `size-adjust`,
     `ascent-override` y `descent-override`; la pila la nombra antes de
     la genérica, así el cambio de fuente no mueve el texto.
4. **CSS crítico.** En línea mientras el HTML con su CSS quepa en unos
   14 KB comprimidos, el primer viaje de red. Si no cabe, en línea solo
   el de la primera pantalla y el resto enlazado.
5. **Hilo principal.** Ningún manejador pasa de 50 ms. Lo pesado se
   parte cediendo el hilo (`await scheduler.yield()`) o va a un worker.
6. **Medición.** El laboratorio corre según `tech/browser-testing.md`,
   contra la compilación. Si campo y laboratorio discrepan, manda el
   campo.
