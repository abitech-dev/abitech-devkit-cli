---
paths:
  - "**/*.astro"
  - "astro.config.*"
  - "src/content.config.ts"
  - "src/content/**"
---

# Astro (sitios de contenido)

DIRECTIVA: HTML generado en el servidor por defecto; JavaScript solo en
las islas que lo justifican.

## Estándares de referencia

- Astro docs: *Islands*, *Content collections*, *View transitions*,
  *Images*, *Internationalization*

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Componente `.vue` para algo sin estado | componente `.astro` |
| `client:load` por costumbre | `client:visible` o `client:idle`; `client:load` solo si responde al primer toque |
| `fetch`, `fs` o `import.meta.glob` en una página | `getCollection()` o `getEntry()` de una colección |
| Frontmatter sin esquema | `defineCollection` con esquema Zod en `src/content.config.ts` |
| `<img>` directa | `<Image>` o `<Picture>` de `astro:assets`, con `alt` |
| Secciones como `#ancla` de una sola página | una página por sección en `src/pages/` |
| `<script is:inline>` con lógica | `<script>` empaquetado por Astro o una isla |
| Enlace interno escrito a mano con el idioma | `getRelativeLocaleUrl()` |

## Reglas

1. **Islas.** Lo interactivo vive en `src/components/islands/` como
   `.vue`. Las props son serializables y la isla funciona sin JS en lo
   esencial (el texto se lee aunque no hidrate).
2. **Datos.** Las páginas solo leen colecciones. Cambiar la fuente
   (Markdown, JSON o una API) es cambiar el `loader` de la colección.
3. **Módulos.**
   - `src/lib/` son funciones puras, sin `Astro`, sin E/S y con prueba.
   - Un componente por archivo, en PascalCase; carpetas en kebab-case.
   - Un componente que pasa de ~200 líneas o repite una sección se
     parte.
4. **Props.** `interface Props` en cada componente; `astro check` sin
   errores ni avisos.
5. **Transiciones.** `<ClientRouter />` en el layout base y
   `transition:name` en lo que persiste entre páginas. Con
   `prefers-reduced-motion: reduce` no hay animación.
6. **Idiomas.** El idioma por defecto va sin prefijo y los demás con el
   suyo (`/en/`). Cada página traducida enlaza a su par.
7. **Imágenes.** `<Picture formats={['avif', 'webp']}>` cumple
   `tech/performance.md` regla 2; la imagen LCP lleva `priority`, que la
   carga `eager` con `fetchpriority="high"`. Las fotos salen sin
   metadatos.
8. **Fuentes y CSS.**
   - En `fonts` de `astro.config`, solo los `weights` y `subsets` que usa
     el CSS. `<Font preload />` va solo en la fuente principal.
   - `build.inlineStylesheets: 'auto'` pone en línea las hojas de menos
     de 4 kB. `'always'` solo si todo el CSS cabe en el presupuesto de
     `tech/performance.md` regla 4.
9. **Estrategia de render por frescura.** Estático por defecto; una ruta
   pasa a servidor solo si su contenido lo exige.

   | El contenido cambia | Estrategia | En Astro |
   | --- | --- | --- |
   | con cada publicación | SSG | `output: 'static'` |
   | cada pocos minutos u horas, igual para todos | ISR | ruta SSR con `Cache-Control: s-maxage=…, stale-while-revalidate` en el CDN |
   | en cada petición o por persona | SSR | `export const prerender = false` y un adaptador |
   | solo en un fragmento de una página estática | híbrido | isla de servidor `server:defer` con respaldo |

10. **CSP.** `security.csp` escribe los hashes en un `<meta>`, pero no
    admite `<ClientRouter />` ni Shiki. Con ellos, la CSP va en la
    cabecera del servidor con el hash de cada `<script is:inline>`
    (`tech/web-security.md`).
