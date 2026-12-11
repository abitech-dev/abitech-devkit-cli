---
paths:
  - "tests/e2e/**"
  - "tests/visual/**"
  - "playwright.config.*"
  - "lighthouserc.*"
---
# Pruebas en navegador — herramientas

DIRECTIVA: E2E, accesibilidad, responsivo, regresión visual y
rendimiento web corren en un navegador real con Playwright, contra la
compilación de producción.

## Herramienta por tipo

| Tipo | Herramienta | Cómo |
| --- | --- | --- |
| E2E | Playwright (Chromium) | un script por pantalla o flujo |
| Compatibilidad | Playwright (Firefox, WebKit) | flujos críticos antes de publicar |
| Accesibilidad | `@axe-core/playwright` | etiquetas `wcag2a`, `wcag2aa`, `wcag21aa`, `wcag22aa` |
| Responsivo | Playwright | anchos 320–1920; `scrollWidth` ≤ `clientWidth` |
| Regresión visual | `@playwright/test` (`toHaveScreenshot`) | misma versión que `playwright` |
| Rendimiento web | Lighthouse sobre el Chromium de Playwright | perfil móvil, presupuestos de `tech/testing.md` |

## Reglas

1. **Contra la compilación.** Sin servidor de desarrollo ni recarga en
   caliente: miden otro código y otro peso.
2. **Accesibilidad automática y a mano.** axe falla con violaciones
   `serious` o `critical`. El teclado se recorre aparte (foco visible,
   orden, escape de ventanas), porque axe no lo ve.
3. **Lighthouse con sesión.** Playwright inicia sesión y abre Chromium
   con puerto de depuración; Lighthouse mide sobre esa sesión. Mediana
   de tres corridas: una sola varía demasiado. Un sitio estático sin
   sesión usa Lighthouse CI con `staticDistDir` sobre la compilación.
4. **Capturas estables.**
   - `reducedMotion: 'reduce'`, `animations: 'disabled'`, `caret: 'hide'`
     y reloj fijo (`page.clock.setFixedTime`).
   - Un contexto propio, como el de la sesión guardada, no hereda el
     `use` de la configuración: se le pasan idioma, zona y movimiento.
   - Se enmascara lo que trae la base (filas, listas, conteos); textos
     fijos, navegación y componentes del kit quedan a la vista.
   - Referencia por sistema (`{platform}` en `snapshotPathTemplate`),
     porque Windows y Linux pintan distinto las fuentes. Corre donde se
     generó; en la CI, solo con referencias de Linux.
   - Pantallas estables a un ancho de celular y uno de laptop, en cada
     tema; corre en el nivel 4.
   - Referencia nueva con `--update-snapshots`, mirando cada imagen antes
     del commit. Al montarla, se altera una referencia y se la ve fallar.
5. **Sin datos ajenos.** Cada script crea lo que usa y lo retira al
   terminar; nunca prueba sobre un registro que no creó.
6. **Rápido por diseño.** La suite del nivel 3 de `tech/testing.md`
   cabe en 10 minutos.
   - Servidor que atiende en paralelo (Apache, Nginx o
     `PHP_CLI_SERVER_WORKERS`) y varios workers de Playwright. Un
     servidor de una petición a la vez obliga a un worker.
   - Los flujos corren en un celular y una laptop; todos los anchos
     solo para responsivo, accesibilidad y capturas.
   - Sesión guardada y reutilizada, no un acceso por prueba.
   - Nunca dos workers con la misma cuenta: el límite de la API es por
     persona. Si un script falla solo en paralelo, usa datos ajenos.
