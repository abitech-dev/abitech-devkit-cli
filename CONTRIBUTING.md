# Contribuir

Esta guía resume lo que revisa la integración continua, para que un PR pase
a la primera.

## Preparar el entorno

Requiere Python 3.11 o mayor y [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/abitech-dev/abitech-devkit-cli.git
cd abitech-devkit-cli
uv sync
uv run python -m unittest discover -s tests
uv run python -m unittest discover -s packages/vscode/tests
```

`uv sync` instala las dos distribuciones del espacio de trabajo en modo
editable, con los comandos `devkit` y `devkit-vscode`.

## Antes de abrir el PR

- El trabajo va en una rama corta desde `main`, `feature/*` o `fix/*`, y
  vuelve a `main` por PR. `main` no acepta push directo.
- Cada cambio de comportamiento lleva su prueba en `tests/` o en
  `packages/vscode/tests/`, vista en rojo antes del arreglo.
- El código sigue funcionando en Python 3.11, la versión mínima que promete
  el paquete, y no suma dependencias de ejecución.
- Lo publicado no lleva rutas de una máquina ni nombres de clientes;
  `tests/test_privacidad.py` lo comprueba.

La integración continua corre las pruebas en Linux, Windows y macOS con
Python 3.11 a 3.14, busca secretos con Gitleaks, audita las dependencias con
pip-audit y construye las dos distribuciones con `twine check --strict`.

## Mensajes de commit

Se usan [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/),
como `feat(cli): agregar el verbo doctor` o
`fix(maquina): leer espejos de machine.toml`.

Cada cambio que nota quien usa el paquete suma su línea en la sección
`[Sin publicar]` del `CHANGELOG.md`, en el mismo PR.

## Publicación

Las versiones siguen [SemVer](https://semver.org/lang/es/), escritas según
[PEP 440](https://peps.python.org/pep-0440/) (`0.2.0`, `0.2.0a1`). Un `fix`
sube el parche, un `feat` la menor y un cambio incompatible la mayor. Las dos
distribuciones comparten número.

1. Un PR cambia `## [Sin publicar]` por la versión con su fecha, por ejemplo
   `## [0.2.0] - 2027-01-15`, deja arriba una sección `[Sin publicar]` vacía
   y sube `version` en `pyproject.toml` y en `packages/vscode/pyproject.toml`.
2. Al unirlo, `release.yml` comprueba que los tres números coincidan, construye
   las distribuciones y crea la etiqueta `v0.2.0` y el release de GitHub con
   esas notas y los archivos adjuntos.
3. Se instala desde la etiqueta con `uv tool install
   git+https://github.com/abitech-dev/abitech-devkit-cli@v0.2.0`.
