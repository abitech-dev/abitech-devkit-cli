---
paths:
  - "**/*.ts"
  - "**/*.tsx"
  - "**/*.mts"
  - "**/*.cts"
  - "tsconfig*.json"
  - "biome.json"
---

# TypeScript

DIRECTIVA: TypeScript estricto; el tipo describe lo que de verdad llega,
no lo que sería cómodo que llegara. La sección «Node» rige solo en un
paquete o CLI de Node, no en una aplicación de Vite.

## Estándares de referencia

- TypeScript Handbook y *TSConfig Reference* · Node.js docs, *ECMAScript
  modules* y *Packages*
- Make Illegal States Unrepresentable · Parse, don't validate
- TSDoc (comentarios de la API pública)

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `any` | `unknown` y un estrechamiento (`typeof`, `in`, guardia de tipo) |
| `as Tipo` para callar al compilador | estrechamiento o `satisfies` |
| `!` (aserción de no nulo) | comprobar y ramificar |
| `enum`, `namespace` | unión de literales o `as const`; módulos |
| `interface` para una unión | `type` |
| `Function`, `object` | la firma o la forma concreta |
| `string` para un rol o un estado | unión de literales (`'owner' \| 'admin'`) |
| `catch (error: any)` | `catch (error)` y estrecharlo |
| `throw "texto"`, `throw new Error` genérico en la API | clase de error propia con `code` estable |
| Objeto público mutable | propiedades `readonly` y `readonly T[]` |
| `// @ts-ignore` | `// @ts-expect-error` con el motivo, o corregir el tipo |

## Reglas

1. **`tsconfig` estricto.** `strict`, `noUncheckedIndexedAccess`,
   `exactOptionalPropertyTypes`, `noImplicitOverride`,
   `verbatimModuleSyntax` e `isolatedModules`; ninguno se relaja. Un
   acceso por índice devuelve `T | undefined` porque eso devuelve en
   ejecución.
2. **Uniones discriminadas.** Un dato con variantes es una unión con un
   campo `kind`, `type` o `estado`, nunca banderas sueltas que se
   contradicen.
3. **Bordes tipados.** Lo que entra de afuera (JSON, YAML, CLI, HTTP,
   `catch`, un evento) llega como `unknown` y se valida una vez; dentro
   circula un tipo propio. Nunca se confía en un `as` sobre datos
   externos.
4. **Lo que puede faltar se declara `| null`.** Declararlo obligatorio
   obliga después a mentir con `!` en cada uso.
5. **Retorno explícito en lo que cruza capas.** Una función exportada que
   usa otro módulo declara su tipo de retorno: cambiarlo sin querer pasa
   a ser un error de compilación.
6. **Errores.** Una clase que extiende `Error` con un `code` en unión de
   literales; quien la captura decide por `code`, no por el texto.
7. **Nombres.** En español según `core/04`, salvo que el `CLAUDE.md` del
   proyecto declare otro idioma (un paquete internacional va en inglés).
   Quedan en inglés los que impone la plataforma o la librería.

## Node (paquete o CLI)

| Prohibido | Usar |
| --- | --- |
| Import relativo sin extensión | `./modulo.js` aunque el archivo sea `.ts` (`NodeNext`) |
| `require`, `module.exports` | `import` y `export` con `"type": "module"` |
| `import fs from "fs"` | `import { readFile } from "node:fs/promises"` |
| `commander`, `yargs` para un CLI chico | `parseArgs` de `node:util` |
| `npm install` en un proyecto con pnpm | `pnpm add` (o `-D`) y el `pnpm-lock.yaml` versionado |
| ESLint y Prettier en un proyecto nuevo | Biome para lint y formato |

1. **Módulos.** `module` y `moduleResolution` en `NodeNext`. Un monorepo
   usa `composite` y referencias entre proyectos (`tsc --build`).
2. **Salida de la CLI.** Muestra `code` y mensaje en una línea, sin
   traza; una excepción inesperada sí se deja subir.
3. **Funciones puras y entrada y salida en el borde.** La lógica recibe
   lo que necesita (lector de archivos, reloj, cliente HTTP) por
   parámetro. Solo el punto de entrada toca disco, red o
   `process.env`; así se prueba sin efectos.
4. **Salida determinista.** Un generador produce los mismos bytes con la
   misma entrada: orden estable, sin fechas ni rutas absolutas en lo
   emitido.
5. **Versiones.** Node mínimo en `engines` y en la CI; la versión de pnpm
   en `packageManager` (con `corepack enable`). Las dependencias de
   desarrollo van con versión exacta.
6. **Puertas.** Pasan antes de dar algo por terminado: `biome check`,
   `tsc --build` (o `--noEmit`) y las pruebas. En la CI se suma
   `pnpm audit --audit-level=high`: un hallazgo alto o crítico bloquea
   (`core/05`).
