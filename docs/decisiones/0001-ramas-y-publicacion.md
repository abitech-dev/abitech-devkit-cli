# 0001. Ramas y publicación

- Estado: reemplazada por [0002](0002-publicar-en-pypi.md)
- Fecha: 2026-12-04

## Contexto

Este repositorio es público y entrega dos distribuciones de Python,
`abitechdev-devkit` y `abitechdev-devkit-vscode`. No tiene servidor ni imagen
de Docker: lo que se entrega es una versión que cada máquina instala con
`uv tool install`. Por ahora se instala desde una etiqueta de git y más
adelante desde PyPI. Solo la última versión recibe arreglos, y nadie de fuera
del equipo aprueba una entrega.

## Decisión

- **`branching/github-flow`, la estrategia 2 de la guía
  [Ramas y ambientes](https://abitech.dev/blog/ramas-y-ambientes).** Hay una
  sola versión, sin oleadas y sin aprobación de fuera, igual que en los
  paquetes Composer.
  - `main` es la única rama larga. El trabajo va en `feature/*` o `fix/*`,
    siempre por PR, y `ci.yml` corre en cada PR.
  - Una regla de GitHub protege `main`. Exige PR con los checks de `ci.yml`
    en verde, historial lineal y prohíbe el push directo y el force-push. No
    exige aprobación mientras haya un solo mantenedor.
- **`release/merge-to-main`.** Publicar es unir el PR que pasa la sección
  `[Sin publicar]` del CHANGELOG a una versión con fecha. Al llegar a `main`,
  `release.yml` comprueba que la versión coincida en el CHANGELOG y en los dos
  `pyproject.toml`, construye las distribuciones y crea la etiqueta `vX.Y.Z`
  con su release de GitHub y los archivos adjuntos.
- **`environments/local-prod`.** `local` es la máquina que prueba el motor
  con `uv sync` y `prod` es la etiqueta publicada.
- **Forma B, no aplica.** No hay imagen que construir ni promover.

## Consecuencias

- Las mismas prácticas que en los paquetes Composer.
- Una versión publicada no se vuelve a etiquetar; un arreglo sale en la
  siguiente.
- Publicar en PyPI suma un job a `release.yml` con *trusted publishing*, sin
  cambiar las ramas.
- Si un día hay que mantener dos versiones a la vez, se revisa esta decisión
  con la skill `choosing-delivery-strategy`.

## Nota posterior

`abitechdev-devkit-vscode` se retiró del repositorio en la 0.11.0. Esta
decisión se conserva tal como se tomó.
