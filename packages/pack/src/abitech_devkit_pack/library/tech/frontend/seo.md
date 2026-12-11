---
paths:
  - "src/pages/**"
  - "src/layouts/**"
  - "src/lib/seo*"
  - "public/robots.txt"
---

# SEO técnico y GEO (sitios públicos)

DIRECTIVA: cada página indexable tiene una URL propia, un título y una
descripción únicos, y lo que leen de ella un buscador o un modelo de
lenguaje sale de datos estructurados que se pueden verificar.

## Estándares de referencia

- Google Search Central: *SEO Starter Guide*, *Structured data*,
  *Localized versions* · schema.org, *Data model* (`@graph`, `@id`)
- The Open Graph protocol · llmstxt.org (propuesta emergente)

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| El mismo `<title>` en varias páginas | título único de 60 caracteres o menos |
| Descripción vacía o repetida | descripción propia de 120 a 160 caracteres |
| Contenido que solo existe tras ejecutar JS | HTML generado en el servidor con URL propia |
| URL con mayúsculas, tildes o fechas | kebab-case estable; si cambia, redirección 301 |
| Imagen informativa sin `alt` | `alt` que la describe; decorativa con `alt=""` |
| Página sin canónica | `<link rel="canonical">` absoluta |
| Traducción sin enlace a su par | `hreflang` recíproco y `x-default` |
| JSON-LD escrito a mano en cada página | una función de `lib/` que lo arma desde los datos |
| Varios bloques JSON-LD sueltos que repiten la persona | un `@graph` cuyos nodos se citan por `@id` |
| La misma imagen Open Graph en todo el sitio | una imagen por página de 1200×630 |

## Reglas

1. **Un solo punto de metadatos.** `src/lib/seo.ts` arma título,
   descripción, canónica y Open Graph; el layout solo los pinta.
2. **Datos estructurados.** Un JSON-LD de schema.org por página, con un
   `@graph` conectado.
   - `WebSite` y `Person` u `Organization` van en toda página, con `@id`
     absoluto y estable (`https://dominio/#persona`).
   - Los nodos de la página (`ProfilePage`, `Article`, `Book`, `Course`)
     citan a los anteriores por `@id` en vez de repetirlos.
   - Cada tipo tiene su prueba de unidad.
3. **Rastreo.** Sitemap generado, `robots.txt` con la línea `Sitemap:`
   absoluta y un RSS por tipo de contenido. Los borradores no se
   publican ni se indexan.
4. **Rendimiento.** El presupuesto de `tech/performance.md` también es
   SEO.
5. **Open Graph.** Cada página tiene su imagen de 1200×630 generada al
   compilar, con `og:image:width`, `og:image:height` y `og:image:alt`, y
   `twitter:card` en `summary_large_image`.
6. **`llms.txt`.** Estándar emergente, sin respaldo declarado de los
   buscadores; se publica porque cuesta poco.
   - En la raíz, generado desde las colecciones como el sitemap.
   - Un `# ` con el nombre del sitio, un `> ` con el resumen y secciones
     `## ` con listas `- [Título](url): descripción`.
   - `## Optional` agrupa lo que un modelo puede omitir.
7. **Verificación.** Una prueba E2E revisa las etiquetas de cada tipo de
   página y Lighthouse da 95 o más en SEO.
