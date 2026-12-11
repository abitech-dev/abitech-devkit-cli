---
paths:
  - "tests/**/*.py"
  - "**/conftest.py"
---

# Pruebas en Python — herramientas

DIRECTIVA: la herramienta de cada tipo de `tech/testing.md` en un
proyecto Python, y cómo se usa para que el resultado sea fiable.

## Herramienta por tipo

| Tipo | Herramienta | Cómo |
| --- | --- | --- |
| Estática | ruff y mypy | `uv run ruff check`, `uv run mypy` con `strict = true` |
| Unidad e integración | pytest | `uv run pytest` |
| Cobertura | pytest-cov | `--cov=src --cov-fail-under=<umbral>` en los módulos críticos |
| Propiedades | hypothesis | validadores y parsers con rangos de entrada amplios |
| Mutación | mutmut | módulos críticos, con el umbral de `tech/testing.md` |
| Código (SAST) | reglas `S` de ruff | `select` incluye `"S"` en la CI |
| Dependencias | pip-audit | `uvx pip-audit` en la CI |

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `unittest.TestCase` en código propio | funciones `test_*` con `assert`, salvo lo que exija el framework |
| Archivos temporales en el repo o en `/tmp` | el fixture `tmp_path` |
| Cambiar `os.environ` a mano | `monkeypatch.setenv` |
| Leer `sys.stdout` a mano | `capsys` |
| Un test por caso copiado y pegado | `@pytest.mark.parametrize` con `ids` legibles |
| `time.sleep`, la hora real | reloj inyectado o `time-machine` |
| Red real | cliente inyectado y un doble en la prueba |

## Reglas

1. **Estructura.** `tests/` espeja a `src/<paquete>/`
   (`tests/validacion/test_fechas.py`). Los fixtures compartidos van en
   `conftest.py` del nivel más bajo que los use.
2. **Nombres.** `test_<comportamiento>` en español, como frase
   (`test_rechaza_un_logro_sin_cifra`).
3. **Herramientas externas.** Para Typst, Pandoc o cualquier binario se
   prueba la lista de argumentos que arma el código. Una sola prueba de
   integración lo ejecuta, marcada `@pytest.mark.integracion` y saltada
   si `shutil.which` no lo encuentra.
4. **Pruebas tipadas.** Los tests pasan `mypy --strict` igual que `src`.
   Los fixtures de pytest se anotan (`capsys: pytest.CaptureFixture[str]`).
5. **Datos de prueba.** Cada prueba arma sus datos mínimos con una
   función fábrica. Nunca se leen los datos reales del proyecto, porque
   cambian y vuelven frágil la prueba.
