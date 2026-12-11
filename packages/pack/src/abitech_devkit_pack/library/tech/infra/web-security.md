---
paths:
  - "astro.config.*"
  - "src/layouts/**"
  - "public/_headers"
  - "**/Caddyfile"
  - "**/nginx*.conf"
---

# Seguridad web (transporte y cabeceras)

DIRECTIVA: concreta para la web las cabeceras de `core/05` regla 6; el
servidor las envía en cada respuesta, también en las de error y en los
assets.

## Estándares de referencia

- OWASP Secure Headers Project · OWASP ASVS 5.0, V3 *Web Frontend
  Security*
- W3C *Content Security Policy Level 3* · MDN *HTTP Observatory* ·
  hstspreload.org

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Sitio que también responde por HTTP | redirección 301 a HTTPS y HSTS |
| HSTS de `max-age` corto o sin subdominios | `max-age=63072000; includeSubDomains`; `preload` solo si todo subdominio sirve HTTPS |
| `'unsafe-inline'` en `script-src` | hash `sha256-…` en un sitio estático; nonce por respuesta con servidor |
| `frame-ancestors` en un `<meta>` | la cabecera `Content-Security-Policy`; en `<meta>` se ignora |
| Comodín de dominio en `script-src` | el origen exacto del proveedor |
| CSP nueva directo en bloqueo | `Content-Security-Policy-Report-Only` primero |
| `Referrer-Policy` del navegador por omisión | `strict-origin-when-cross-origin` |

## Reglas

1. **Un sitio para las cabeceras.** La configuración del servidor
   (Caddyfile, nginx o `_headers` del hosting) las declara todas; la
   página no las repite. La excepción es la CSP en `<meta>` que genera
   el framework (`tech/astro.md`).
2. **CSP de partida.** `default-src 'self'; object-src 'none';
   base-uri 'self'; form-action 'self'; frame-ancestors 'none';
   upgrade-insecure-requests`, más `script-src` y `style-src` con sus
   hashes. Cada tercero suma su origen solo en la directiva que usa.
3. **Hash o nonce.**
   - Sitio estático, hash de cada script en línea calculado en la
     compilación. Si el script cambia, su hash cambia en el mismo build.
   - Con servidor, nonce aleatorio de 128 bits o más por respuesta,
     nunca reutilizado ni guardado en una caché compartida.
4. **Verificación.** La prueba de humo tras desplegar revisa las
   cabeceras de una página, un asset y un 404 (`curl -sI`). HTTP
   Observatory de MDN da A o más.
