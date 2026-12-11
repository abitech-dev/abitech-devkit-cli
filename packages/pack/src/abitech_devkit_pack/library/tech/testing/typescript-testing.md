---
paths:
  - "**/*.test.ts"
  - "**/test/**/*.ts"
  - "**/__golden__/**"
  - "vitest.config.*"
---

# Pruebas en TypeScript — herramientas

DIRECTIVA: la herramienta de cada tipo de `tech/testing.md` en un
proyecto TypeScript de Node, y cómo se usa para que el resultado sea
fiable.

## Herramienta por tipo

| Tipo | Herramienta | Cómo |
| --- | --- | --- |
| Estática | Biome y `tsc` | `biome check` y `tsc --build` en cero errores |
| Unidad e integración | Vitest | `vitest run`, pruebas en `test/` junto a `src/` |
| Contrato de salida | archivos de referencia | `toMatchFileSnapshot` en `test/__golden__/` |
| Propiedades | fast-check | parsers y emisores: emitir, leer y comparar |
| Cobertura | `@vitest/coverage-v8` | umbral en los módulos críticos |
| Dependencias | `pnpm audit` | `--audit-level=high` en la CI |

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| Aceptar un golden con `-u` sin mirar | `-u` y revisar el diff: solo cambia lo que el cambio pretendía |
| Red real | el cliente inyectado y un doble, o `msw` en el borde HTTP |
| `setTimeout` o la hora real | `vi.useFakeTimers()` o un reloj inyectado |
| Mock de la clase bajo prueba | doble solo en el borde (disco, red, reloj) |
| Un formateador que reescribe goldens | excluir `__golden__` en Biome |

## Reglas

1. **Estructura.** `packages/<paquete>/test/` espeja a `src/`; los
   contratos de prueba compartidos van en `fixtures/` en la raíz.
2. **Nombres.** `it("<comportamiento>")` como frase, en el idioma del
   proyecto (`it("refuses a secret that has a value")`).
3. **Determinismo.** Una prueba compara dos corridas del mismo
   generador; si difieren, el generador tiene un orden inestable o una
   fecha.
4. **Prueba real de lo emitido.** Una colección, un cliente o un archivo
   generado se ejecuta al menos una vez con su herramienta real (newman,
   `bru`, el compilador) contra un simulador, no solo contra el golden.
5. **Pruebas tipadas.** Los tests compilan con el mismo `tsconfig`
   estricto; `any` se admite solo para navegar JSON emitido, desactivado
   por carpeta en Biome.
