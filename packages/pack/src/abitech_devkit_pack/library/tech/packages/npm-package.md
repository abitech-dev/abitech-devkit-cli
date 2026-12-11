---
paths:
  - "package.json"
  - "packages/*/package.json"
  - "pnpm-workspace.yaml"
  - ".changeset/**"
  - ".github/workflows/**"
---

# Paquete npm

DIRECTIVA: el paquete se instala en proyectos que no conoce; publica
solo su API, con versiones que no rompen sin aviso y procedencia
verificable.

## Estándares de referencia

- npm docs, *package.json*, *Trusted publishing* y *Provenance* ·
  Node.js docs, *Packages* (`exports`)
- Semantic Versioning 2.0 · Changesets · Keep a Changelog 1.1

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `main` sin `exports` | `exports` con `types` primero e `import` |
| Publicar todo el directorio | `files: ["dist"]` y revisar con `npm pack --dry-run` |
| `"version"` editado a mano | `changeset` en el PR y `changeset version` al publicar |
| `npm publish` desde una laptop o con un token guardado | GitHub Actions con *trusted publishing* (OIDC) y `--provenance` |
| Dependencia entre paquetes del monorepo con versión fija | protocolo `workspace:^` |
| El contrato de plugins en `dependencies` del plugin | `peerDependencies` con el rango que soporta |
| Nombre sin scope o con la marca en el nombre | `@<marca>/<producto>-<componente>` (`core/01`, regla 6) |

## Reglas

1. **Manifiesto.** `name`, `version`, `description`, `license`,
   `repository` con `directory`, `engines`, `type: "module"`,
   `exports` y `files`. Un CLI declara `bin` apuntando a un archivo con
   `#!/usr/bin/env node`.
2. **API pública.** Es lo que sale por `exports`, los tipos exportados y
   el formato de configuración. Nada fuera de `exports` es contrato; un
   import a `dist/interno` no está soportado.
3. **Versión.**
   - SemVer sobre la API pública: quitar o cambiar algo sube la mayor; en
     `0.x`, la menor.
   - Todo cambio visible trae su changeset en el mismo PR. Publicar crea
     el CHANGELOG de cada paquete y el tag.
   - Lo que se va a quitar se marca obsoleto al menos una versión menor
     antes, con aviso en tiempo de ejecución.
4. **Formatos versionados.** El modelo interno, el contrato de plugins y
   el archivo de configuración llevan su propio número de versión; un
   cambio que rompe trae su migración.
5. **Publicación.** Solo desde la CI, con *trusted publishing* de npm y
   procedencia. La cuenta y la organización con verificación en dos
   pasos. Antes, `npm pack --dry-run` confirma que no viajan pruebas,
   fuentes de `fixtures/`, `.claude/` ni `CLAUDE.md`.
6. **Archivos del repositorio.** `LICENSE`, `README` (instalación, uso
   mínimo y estado), `CONTRIBUTING` (con DCO si es abierto), `SECURITY`
   con un canal privado y `CODE_OF_CONDUCT` en un proyecto abierto.
7. **Soporte.** La CI prueba la versión mínima de Node de `engines` y la
   LTS más reciente; ampliar el rango exige probar los dos extremos.

## Trampas

1. **El *trusted publisher* se configura en un paquete que ya existe.**
   La primera vez se publica a mano una versión de arranque
   (`npm pkg set version=0.0.1-arranque.0`, luego
   `npm publish --tag arranque --provenance=false`), se configura el
   *trusted publisher* y la CI publica la versión real. Después, en la
   versión real se fija `latest` (`npm dist-tag add`) y se despublica la
   de arranque.
2. **Sin «Allow npm publish» la CI solo deja la versión en espera.** El
   *trusted publisher* permite por defecto `npm stage publish`, y la
   versión queda en «Staged Packages» hasta aprobarla a mano.
3. **`version` es un script reservado.** `npm version` lo ejecuta solo; el
   de changesets se llama `version-packages`. El sufijo `-stage` también
   está reservado.
4. **En WSL, `npm login` y `npm publish` no abren el navegador.** Con
   `BROWSER=true` esperan, y el enlace se abre a mano en Windows.
