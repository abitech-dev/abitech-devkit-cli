# Crear un pack de contenido

Un pack reparte reglas, skills y perfiles entre varios repositorios
centrales sin copiarlos. Es un paquete de Python que registra una carpeta
de contenido, y el central lo activa por nombre.

!!! note "Requisitos"

    - Un repositorio central con el que `devkit apply` ya configura proyectos
      ([tutorial](../tutoriales/primer-repositorio-central.md)).
    - El contrato que debe cumplir figura en
      [Contratos](../referencia/contratos.md#pack).

## 1. La estructura

```text title="Estructura"
mi-pack/
  pyproject.toml
  src/mi_pack/
    __init__.py
    global/rules/core/commits.md
    library/tech/backend/go.md
```

`global/`, `library/`, `profiles/` y `agents/` tienen la misma forma que
en el repositorio central. Un pack lleva solo las que usa.

## 2. El módulo

`src/mi_pack/__init__.py`:

```python
from pathlib import Path

NOMBRE = "mi-pack"
API_VERSION = 1
RAIZ = Path(__file__).parent
```

Si su norma de escritura pide revisar algo que el motor no revisa, el
módulo declara además `revisar_regla`, descrita en [Revisión
propia](../referencia/contratos.md#revisión-propia).

## 3. El registro

`pyproject.toml`:

```toml
[project]
name = "mi-pack"
version = "0.1.0"
requires-python = ">=3.11"

[project.entry-points."devkit.packs"]
mi-pack = "mi_pack"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

## 4. Instalarlo junto al motor

```bash
uv tool install --force abitechdev-devkit --with ./mi-pack
```

Con `--with-editable ./mi-pack`, `devkit pull` escribe en la copia del
pack lo editado en un proyecto.

## 5. Activarlo en el central

En la primera línea de `devkit.toml`:

```toml
paquetes = ["mi-pack"]
```

Solo cuentan los packs que nombra `paquetes`, porque sus hooks corren en
la máquina. Ahora un proyecto puede elegir `go`:

```toml
[proyectos.mi-app]
modo = "privado"
mas = ["python", "go"]
```

## Comprobar

```bash
devkit plan mi-app
```

```text title="Salida"
mi-app: 2 cambios
  cambiar: <central>/devkit.lock
  crear: .claude/rules/tech/go.md
```

## Qué gana el central

- Un archivo del central con la misma ruta pisa el del pack, en la base,
  la biblioteca y los perfiles. Los demás archivos del pack siguen
  llegando: `global/rules/core/commits.md` en el central reemplaza solo
  esa regla.

## Problemas frecuentes

| Síntoma | Causa y arreglo |
| --- | --- |
| `Pack sin instalar en devkit.toml: mi-pack` | el paquete no está en el entorno de `devkit`; repita el paso 4 |
| `El pack mi-pack no declara RAIZ` | falta un atributo del paso 2 |
| `El pack mi-pack cumple la versión 2 del contrato` | el pack y el motor no coinciden; instale versiones compatibles |
| `Dos paquetes registran el pack mi-pack` | dos distribuciones usan el mismo nombre; desinstale una |
