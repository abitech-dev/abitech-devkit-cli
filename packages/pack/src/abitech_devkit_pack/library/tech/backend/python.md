---
paths:
  - "**/*.py"
  - "pyproject.toml"
---

# Python

DIRECTIVA: Python 3.13 gestionado con `uv`, tipado estricto y las
herramientas de la biblioteca estándar antes que código propio.

## Estándares de referencia

- PEP 8 (vía ruff) · PEP 484 y PEP 695 (tipos) · PEP 621 (`pyproject.toml`)
- PEP 257 (docstrings) · Python Packaging User Guide, *src layout*

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `pip install`, `requirements.txt`, `python -m venv` | `uv add` o `uv add --dev`, `uv sync` y `uv.lock` versionado |
| `python script.py`, `pytest` sin `uv` | `uv run <comando>` |
| `black`, `isort`, `flake8` | `ruff format` y `ruff check` |
| `List[str]`, `Optional[X]`, `Union[A, B]` | `list[str]`, `X \| None`, `A \| B` |
| `TypeVar` más `Generic` en código nuevo | `class Caja[T]:` y `def primero[T](x: list[T]) -> T:` |
| `dict` sin forma para un dato del dominio | modelo Pydantic en el borde, `dataclass(frozen=True)` dentro |
| `os.path`, `open()` sin `encoding` | `pathlib.Path` y `read_text(encoding="utf-8")` |
| `print` para diagnosticar | `logging` con un `logger` por módulo |
| `except Exception: pass` | la excepción concreta y `raise NuevaError(...) from error` |
| `# type: ignore` a secas | `# type: ignore[codigo]` con el motivo, o corregir el tipo |
| `subprocess` con `shell=True` y una cadena | lista de argumentos y `check=True` (`core/05`) |
| `yaml.load`, `pickle` con datos de fuera | `yaml.safe_load`, JSON validado |
| `assert` para validar una entrada | `raise ValueError` o validación Pydantic, porque `-O` quita los `assert` |

## Reglas

1. **Proyecto con `uv`.** La versión de Python va en `.python-version`,
   las dependencias en `pyproject.toml` y las de desarrollo en
   `[dependency-groups] dev`. Un paquete nuevo pasa por `uv add`, nunca
   se edita la lista a mano.
2. **Layout `src/`.** El paquete vive en `src/<paquete>/` y los comandos
   se declaran en `[project.scripts]`. Prohibido tocar `sys.path`.
3. **Tipado estricto.** `mypy --strict` en cero errores sobre `src` y
   `tests`. `Any` solo en el borde con una librería sin tipos, y se
   convierte a un tipo propio en la primera línea.
4. **Datos del dominio.** Lo que entra de afuera (YAML, JSON, CLI, HTTP)
   se valida una vez con Pydantic. Dentro circulan modelos inmutables
   (`frozen=True`), no diccionarios.
5. **Windows y UTF-8.** La codificación por defecto en Windows es cp1252,
   así que todo archivo, `subprocess` (`text=True, encoding="utf-8"`) y
   salida con emojis o tildes declara UTF-8. Un CLI que imprime emojis
   llama a `sys.stdout.reconfigure(encoding="utf-8")` al arrancar.
6. **Nombres.** En español según `core/04`. Quedan en inglés los que
   impone Python o el framework (`main`, `__init__`, `setUp`).
7. **Puertas.** Pasan antes de dar algo por terminado:
   `uv run ruff check`, `uv run ruff format --check`, `uv run mypy` y
   `uv run pytest`. En la CI se suma `uvx pip-audit`: un hallazgo alto o
   crítico bloquea (`core/05`).
