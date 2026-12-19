# 0002. Publicar en PyPI al unir el PR de versión

- Estado: aceptada
- Fecha: 2026-12-14
- Reemplaza a [0001](0001-ramas-y-publicacion.md)

## Contexto

Desde la 0.2.0, el repositorio entrega tres distribuciones en PyPI:
`abitechdev-devkit`, `abitechdev-devkit-pack` y `abitechdev-devkit-vscode`.
La 0001 las instalaba desde una etiqueta de git y dejaba PyPI para más
adelante.

La primera subida a PyPI pidió una aprobación manual del ambiente `pypi`
y creaba la etiqueta antes de subir. Así, una subida fallida dejaba una
etiqueta publicada sin su versión en PyPI. Los paquetes de PyPI de abitech,
como `abitech-antibot-django`, publican al unir el PR y etiquetan después.

## Decisión

Siguen las tres prácticas de la guía
[Ramas y ambientes](https://abitech.dev/blog/ramas-y-ambientes):

- **`branching/github-flow`.** `main` es la única rama larga. El trabajo
  va en `feature/*` o `fix/*`, siempre por PR, y `ci.yml` corre en cada PR.
  La regla «Proteger main» exige PR con los checks en verde, historial
  lineal y prohíbe el push directo y el force-push.
- **`release/merge-to-main`.** Unir el PR que pasa `[Sin publicar]` a una
  versión con fecha es la aprobación; no hay otra. `release.yml` corre así:
  1. Comprueba que la versión coincida en el CHANGELOG, los tres
     `pyproject.toml` y el `plugin.json` del pack.
  2. Construye, genera el SBOM y firma la procedencia.
  3. Sube a TestPyPI y luego a PyPI con *trusted publishing*, sin tokens.
  4. Crea la etiqueta `vX.Y.Z` y el release de GitHub.
- **`environments/local-prod`.** `local` es la máquina que prueba el motor
  con `uv sync` y `prod` es la versión publicada en PyPI.
- Los ambientes `testpypi` y `pypi` solo aceptan despliegues desde `main`,
  sin revisor.

## Consecuencias

- Las mismas prácticas y el mismo orden que `abitech-antibot-django`.
  Sumamos TestPyPI, el SBOM, la atestación y Scorecard, que no cambian las
  ramas.
- Sin subida a PyPI no hay etiqueta. Un fallo se relanza desde *Actions*:
  el paso de subida omite los archivos que ya están en el índice.
- Una versión publicada no se vuelve a subir, porque PyPI no deja
  reemplazar un archivo; un arreglo sale en la siguiente.
- Una distribución nueva se da de alta de una en una. PyPI no admite dos
  *pending publishers* iguales para proyectos distintos.
- Si un día hay que mantener dos versiones a la vez, se revisa esta
  decisión con la skill `choosing-delivery-strategy`.

## Nota posterior

`abitechdev-devkit-vscode` y el plugin de Claude Code del pack, con su
`plugin.json`, se retiraron en la 0.11.0. Esta decisión se conserva tal
como se tomó.
