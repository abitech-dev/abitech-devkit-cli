---
paths:
  - "**/*.test.{ts,tsx}"
  - "src/tests/**"
  - "vitest.config.*"
---

# Pruebas en React — herramientas

DIRECTIVA: la herramienta de cada tipo de `tech/testing.md` en un
frontend con React, y cómo se usa para probar lo que ve la persona.

## Herramienta por tipo

| Tipo | Herramienta | Cómo |
| --- | --- | --- |
| Estática | `tsc --noEmit` (y ESLint si el proyecto lo tiene) | cero errores |
| Unidad | Vitest | decisiones puras y hooks sin DOM |
| Componente | Vitest + `@testing-library/react` + `user-event` | jsdom |
| Integración de UI | Vitest con la pantalla montada | HTTP falso en el módulo del cliente |
| Cobertura | `@vitest/coverage-v8` | umbral en `lib/` y en las decisiones |
| Dependencias | `npm audit --omit=dev` | en CI; alto o crítico bloquea |

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `container.querySelector('.boton')` | `getByRole('button', { name })` |
| `getByTestId` como primera opción | rol, etiqueta o texto |
| `fireEvent.change` | `userEvent.type` |
| `await new Promise(r => setTimeout(r, 50))` | `findBy*` o `waitFor` |
| Probar el estado interno de un hook | lo que ve la persona |
| `expect(elemento).toBeTruthy()` | `toBeInTheDocument()` |

## Reglas

1. **Consultas por rol y texto accesible.** Si la prueba no encuentra el
   botón por su nombre, al botón le falta nombre accesible: es un fallo
   real, no de la prueba.
2. **Falso en el borde.** Se sustituye el módulo del cliente HTTP
   (`vi.mock`), nunca axios por dentro ni la función bajo prueba.
3. **Decisión difícil de montar, función pura.** Si probarla exige montar
   media aplicación, se extrae a un `.ts` sin React y se prueba esa.
4. **Tiempo controlado.** `vi.useFakeTimers()` para esperas, cuentas
   atrás y reintentos.
