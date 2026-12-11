---
paths:
  - "tests/js/**"
  - "**/*.test.{js,ts}"
  - "**/*.spec.{js,ts}"
  - "vitest.config.*"
---
# Pruebas en Vue — herramientas

DIRECTIVA: la herramienta de cada tipo de `tech/testing.md` en el
frontend con Vue, y cómo se usa para probar lo que ve la persona.

## Herramienta por tipo

| Tipo | Herramienta | Cómo |
| --- | --- | --- |
| Estática | `vue-tsc --noEmit` y ESLint (`eslint-plugin-vue`) | cero errores y cero warnings |
| Unidad | Vitest | utilidades y composables, sin DOM |
| Componente | Vitest + `@vue/test-utils` o `@testing-library/vue` | jsdom |
| Integración de UI | Vitest con la página montada | HTTP falso en el módulo del cliente |
| Cobertura | `@vitest/coverage-v8` | umbral en `lib/` y composables |
| Dependencias | `npm audit --omit=dev` | en CI; alto o crítico bloquea |

## Reglas

1. **Falso en el borde.** Se sustituye el módulo del cliente HTTP
   (`vi.mock`), nunca axios por dentro ni el componente bajo prueba.
2. **Tiempo controlado.** `vi.useFakeTimers()` para debounce y
   reintentos; `flushPromises()` en vez de esperas.
3. **Lo visible.** Texto, roles, atributos y eventos emitidos; nunca
   `wrapper.vm`.
