# Contribuir

Esta guía resume lo que revisa la integración continua, para que un PR pase
a la primera. Quien participa acepta el
[código de conducta](CODE_OF_CONDUCT.md).

## Preparar el entorno

Requiere Python 3.11 o mayor y [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/abitech-dev/abitech-devkit-cli.git
cd abitech-devkit-cli
uv sync
uv run python -m unittest discover -s tests
uv run python -m unittest discover -s packages/pack/tests
uv run --no-project --with-requirements .github/requisitos/revision.txt ruff check
uv run --with-requirements .github/requisitos/revision.txt mypy
```

`uv sync` instala las dos distribuciones del espacio de trabajo en modo
editable, con el comando `devkit` y el pack `estandar`.

El sitio de documentación sale de `docs/` y de `mkdocs.yml`. Se revisa en
local con:

```bash
uv run --no-project --with-requirements docs/requirements.txt mkdocs serve --strict
```

## Antes de abrir el PR

- El trabajo va en una rama corta desde `main`, `feature/*` o `fix/*`, y
  vuelve a `main` por PR. `main` no acepta push directo.
- Cada cambio de comportamiento lleva su prueba en `tests/` o
  `packages/pack/tests/`, vista en rojo antes del arreglo.
- El código sigue funcionando en Python 3.11, la versión mínima que promete
  el paquete, y no suma dependencias de ejecución.
- Lo publicado no lleva rutas de una máquina ni nombres de clientes;
  `tests/test_privacidad.py` lo comprueba. Los nombres prohibidos se leen
  del archivo que indica `DEVKIT_NOMBRES_PRIVADOS`, fuera del repositorio;
  la CI lo arma con el secreto del mismo nombre.

La integración continua corre las pruebas en Linux, Windows y macOS con
Python 3.11 a 3.14, revisa el código con ruff y los tipos con mypy, busca
secretos con Gitleaks, audita las dependencias con
pip-audit, valida la base y la biblioteca del pack y construye las dos
distribuciones con `twine check --strict`. El flujo de documentación compila
el sitio con `mkdocs build --strict` en cada PR y en `main`. Lo publica en
GitHub Pages con cada versión estable, desde `release.yml`. Una corrección
de la documentación entre versiones se publica con «Run workflow» y la
etiqueta vacía, que toma `main`.

La CI instala sus herramientas desde `.github/requisitos/*.txt` y
`docs/requirements.txt`, con hashes, y construye sin aislamiento para no
descargar nada sin verificar. Cada `.txt` sale de su `.in`; tras cambiar uno,
se regenera así y Dependabot sube las versiones después.

```bash
uv pip compile --universal --python-version 3.11 --generate-hashes --no-header revision.in -o revision.txt
```

## Cambiar el contenido del pack

Las reglas, skills, hooks y perfiles viven en
`packages/pack/src/abitech_devkit_pack/`. Una regla de la biblioteca con
casos (`<regla>.cases.json`) se prueba con
`uv run python packages/pack/scripts/check_library_cases.py --solo tech/<regla>`,
que abre sesiones reales de Claude Code. El contenido no nombra clientes:
los ejemplos usan `acme` y `contoso`.

## Escribir la documentación

El sitio vive en `docs/` y se sirve con
`uv run --no-project --with-requirements docs/requirements.txt mkdocs serve`. Un ejemplo que
funciona usa nombres fijos, `acme` para la organización y `mi-app` para el
proyecto, resaltados y con una frase que dice que se cambian. Un valor que
solo conoce quien lee va como `<ruta de su proyecto>`. Cada salida que
muestra una página se copia de una ejecución real. `docs/README.md` dice
qué página es dueña de cada tema.

## Con qué está hecho

| Capa | Tecnología | Por qué |
| --- | --- | --- |
| Motor | Python 3.11 o superior, solo biblioteca estándar | ninguna dependencia que auditar (`dependencies = []`) |
| Extensión | *entry points* `devkit.packs` y `devkit.adaptadores`, leídos con `importlib.metadata` | un pack o un adaptador se instala como paquete, sin tocar el motor |
| Configuración | TOML (`devkit.toml`, `machine.toml`, `devkit.lock`) validado contra esquemas JSON Schema propios | se lee y se revisa en un PR |
| Git | hook `commit-msg`, `.git/info/exclude`, `git worktree` y `gh` para `save --pr` | la norma se cumple en git, sea cual sea el agente |
| Agentes | Claude Code (`~/.claude`, `.claude/`, reglas con `paths`) y el formato `AGENTS.md` con `.agents/` | un adaptador por formato |
| Distribución | uv y PyPI; atestación PEP 740, procedencia SLSA y SBOM CycloneDX por versión | lo instalado se comprueba contra el repositorio, según [Verificar una versión](https://abitech-dev.github.io/abitech-devkit-cli/guias/verificar-una-version/) |
| Pruebas | `unittest` en Python 3.11 a 3.14 sobre Linux, Windows y macOS | sin dependencias de desarrollo en el motor |

## Mensajes de commit

Se usan [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/),
como `feat(cli): agregar el verbo doctor` o
`fix(maquina): leer espejos de machine.toml`.

Cada cambio que nota quien usa el paquete suma su línea en la sección
`[Sin publicar]` del `CHANGELOG.md`, en el mismo PR.

## Publicación

Las versiones siguen [SemVer](https://semver.org/lang/es/), escritas según
[PEP 440](https://peps.python.org/pep-0440/) (`0.2.0`, `0.2.0a1`). Un `fix`
sube el parche y un `feat` la menor. Mientras la versión empiece por 0, un
cambio incompatible también sube la menor. Las distribuciones comparten
número.

Una versión reúne los cambios de varios PR; no se publica una por PR.

1. Un PR cambia `## [Sin publicar]` por la versión con su fecha, por ejemplo
   `## [0.2.0] - 2027-01-15`, deja arriba una sección `[Sin publicar]` vacía
   y sube `version` en `pyproject.toml` y `packages/pack/pyproject.toml`.
   Si la versión cambia algún mensaje del comando, el mismo PR vuelve a
   copiar las salidas de «Primeros pasos» y de la portada del sitio desde
   una ejecución real.
2. Unirlo es la aprobación. `release.yml` comprueba que los dos números
   coincidan, construye las distribuciones, genera el SBOM y firma la
   procedencia.
3. El mismo flujo sube a TestPyPI y luego a PyPI con *trusted publishing*,
   sin tokens guardados, y solo entonces crea la etiqueta `v0.2.0` y el
   release de GitHub con esas notas y los archivos adjuntos. Un job fallido
   se relanza desde *Actions* sin riesgo, porque omite los archivos ya
   subidos. El porqué figura en el
   [ADR 0002](docs/decisiones/0002-publicar-en-pypi.md).
