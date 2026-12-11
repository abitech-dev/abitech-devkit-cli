---
paths:
  - "pyproject.toml"
  - "src/**/*.py"
  - "tests/**/*.py"
  - "CHANGELOG.md"
  - ".github/workflows/**"
---

# Paquete Python (PyPI)

DIRECTIVA: el paquete se instala en proyectos que no conoce; publica solo
su API, con versiones que no rompen sin aviso y procedencia verificable.

## Estándares de referencia

- Python Packaging User Guide, *Writing your pyproject.toml* y *Trusted
  publishers* · PEP 621 · PEP 561 (`py.typed`)
- Semantic Versioning 2.0 · Keep a Changelog 1.1
- Django docs, *How to write reusable apps*

## Tabla anti-vanilla

| Prohibido | Usar |
| --- | --- |
| `setup.py` o `setup.cfg` | `pyproject.toml` con `[build-system]` de `hatchling` |
| `"version"` editado en dos sitios | una sola versión en `pyproject.toml`, leída con `importlib.metadata` |
| `twine upload` desde una laptop o con un token guardado | GitHub Actions con *trusted publishing* (OIDC) |
| `uv.lock` en el paquete publicado | rangos en `dependencies`; el lock solo para la CI del repositorio |
| Dependencia opcional en `dependencies` | `[project.optional-dependencies]` (`pip install pkg[drf]`) e import dentro de la función |
| `settings.MI_CLAVE` suelta del host | un solo diccionario `<PAQUETE>` en `settings`, leído por una función con defaults |
| Nombre sin marca o distinto entre repo y PyPI | `abitechdev-<producto>-<framework>` (`core/01`, regla 6) |

## Reglas

1. **Manifiesto.** `name`, `version`, `description`, `readme`,
   `license` (SPDX), `requires-python`, `authors`, `classifiers` con las
   versiones soportadas, `urls` y `dependencies` con rangos.
2. **API pública.** Lo que exporta `src/<paquete>/__init__.py` en
   `__all__` y el formato de su configuración. Lo que empieza con `_` o no
   está en `__all__` no es contrato. Lleva `py.typed` para que el host
   reciba los tipos.
3. **Versión.**
   - SemVer sobre la API pública: quitar o cambiar algo sube la mayor; en
     `0.x`, la menor.
   - Todo cambio visible entra en `[Sin publicar]` del `CHANGELOG.md` en
     el mismo PR. Publicar fecha esa sección y sube `version` en un PR; al
     unirlo, la Action crea el tag `vX.Y.Z` y publica.
   - Lo que se va a quitar emite `DeprecationWarning` al menos una versión
     menor antes.
4. **Publicación.** Solo desde la CI, con *trusted publishing* de PyPI y
   el entorno `pypi` de GitHub. Antes, `uv build` y la lista del `.whl`
   confirman que no viajan `tests/`, `.claude/` ni `CLAUDE.md`.
5. **Dependencias mínimas.** Lo que trae la biblioteca estándar no suma
   paquete (`urllib.request` para un POST con timeout). Cada dependencia
   declara su rango mínimo probado.
6. **Soporte.** La CI prueba la combinación mínima y la máxima de Python
   y del framework que promete `classifiers`; ampliar el rango exige
   probar los dos extremos.
7. **Archivos del repositorio.** `LICENSE`, `README` (instalación, uso
   mínimo y estado), `CHANGELOG`, `CONTRIBUTING`, `SECURITY` con canal
   privado y `CODE_OF_CONDUCT` si es abierto.
8. **Pruebas** según `tech/python-testing.md`; la red se reemplaza en el
   borde (`urllib` con un doble), nunca se llama al proveedor real.

## Relación con `tech/django`

Rige en una app reutilizable, salvo lo que es de un proyecto.

| De `tech/django` | En un paquete |
| --- | --- |
| Settings leídos con `os.environ` | el host los pasa en `settings.<PAQUETE>`; el paquete no lee el entorno |
| Modelos y migraciones del dominio | solo si el paquete es dueño de la tabla |
| Vistas y URLs del proyecto | el paquete expone campos, validadores o decoradores; las rutas las decide el host |
| `INSTALLED_APPS` obligatorio | solo si trae modelos, plantillas o comandos |
| Pruebas con la base del proyecto | `pytest-django` con un `settings` mínimo dentro de `tests/` |
