# Crear un pack

Para quien administra las reglas de varios repositorios de configuración y
quiere compartirlas sin copiarlas. Al terminar, un proyecto podrá elegir
reglas de su pack.

Un pack es un paquete de Python que registra una carpeta de contenido.
Cada repositorio de configuración lo activa por nombre. Requiere un
proyecto ya sumado. El contrato completo está en
[Contratos](../referencia/contratos.md#pack).

1. [Crear las carpetas](#crear-las-carpetas)
2. [Declarar el módulo](#declarar-el-módulo)
3. [Registrar el pack en pyproject.toml](#registrar-el-pack-en-pyprojecttoml)
4. [Instalarlo junto al motor](#instalarlo-junto-al-motor)
5. [Activarlo en el repositorio de configuración](#activarlo-en-el-repositorio-de-configuración)

<div class="dk-etapa" markdown>

## Crear las carpetas

Al terminar este paso, tendrá la estructura del paquete con una regla de
base y una de biblioteca.

```text title="Estructura"
mi-pack/
  pyproject.toml
  src/mi_pack/
    __init__.py
    global/rules/core/commits.md
    library/tech/backend/go.md
```

- `global/` es la base, que llega a `~/.claude`.
- `library/` es la biblioteca, de la que cada proyecto elige.
- `profiles/` y `agents/` son opcionales.

Tienen la misma forma que en un repositorio de configuración. Un pack lleva
solo las que usa.

</div>

<div class="dk-etapa" markdown>

## Declarar el módulo

Al terminar este paso, el módulo dirá su nombre, su versión de contrato y
dónde está su contenido.

```python title="src/mi_pack/__init__.py"
from pathlib import Path

NOMBRE = "mi-pack"
API_VERSION = 1
RAIZ = Path(__file__).parent
```

Si su norma de escritura pide revisar algo que el motor no revisa, declare
además `revisar_regla`, según
[Revisión propia](../referencia/contratos.md#revisión-propia).

</div>

<div class="dk-etapa" markdown>

## Registrar el pack en pyproject.toml

Al terminar este paso, el motor encontrará el pack por su nombre.

```toml title="pyproject.toml"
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

</div>

<div class="dk-etapa" markdown>

## Instalarlo junto al motor

Al terminar este paso, el pack estará en el mismo entorno que `devkit`.

```bash
uv tool install --force abitechdev-devkit --with ./mi-pack
```

- Si también usa el pack `estandar`, sume `--with abitechdev-devkit-pack`.
- Si va a editar el pack desde un proyecto, instálelo con
  `--with-editable ./mi-pack`. Así `devkit save` guarda en su carpeta.

</div>

<div class="dk-etapa" markdown>

## Activarlo en el repositorio de configuración

Al terminar este paso, un proyecto recibirá la regla `go` del pack.

En `paquetes`, al inicio de `devkit.toml`, nombre su pack antes de
`estandar`. Después sume `go` a un proyecto con `mas`. Cambie `mi-app` por
el suyo.

```toml title="devkit.toml (fragmento)" hl_lines="1 6"
paquetes = ["mi-pack", "estandar"]

[proyectos.mi-app]
modo = "privado"
extends = ["python-cli"]
mas = ["go"]
```

El perfil `python-cli` viene de `estandar`. Sin `estandar` en la lista,
`plan` se detiene porque no lo encuentra.

```bash
devkit plan mi-app
```

Debería ver:

```text
mi-app: 2 cambios
  cambiar: ~/dev/acme-devkit-config/devkit.lock
  crear: .claude/rules/tech/go.md
```

devkit usa solo los packs que nombra `paquetes`, aunque haya otros
instalados. Un pack trae hooks que corren en su máquina, y así ninguno
entra sin que el repositorio lo pida. Un archivo del repositorio con la
misma ruta pisa el del pack, y los demás siguen llegando.

</div>

## Compartirlo con un equipo

- Con `paquetes = ["mi-pack", "estandar"]`, ante un mismo archivo gana el
  primero de la lista.
- Con `paquetes = ["mi-pack"]`, el equipo deja el pack `estandar` y trae
  toda su base del propio. Los perfiles y las reglas de `estandar` dejan
  de existir para sus proyectos.
- Fije su versión en `requirements.txt`, junto al motor. Así cada persona
  instala la misma con `uv tool install`.

## Problemas frecuentes

| Síntoma | Causa y arreglo |
| --- | --- |
| `Pack sin instalar en devkit.toml: mi-pack` | el paquete no está en el entorno de `devkit`; repita el paso 4 |
| `El pack mi-pack no declara RAIZ` | falta un atributo del paso 2 |
| `El pack mi-pack cumple la versión 2 del contrato` | el pack y el motor no coinciden; instale versiones compatibles |
| `Dos paquetes registran el pack mi-pack` | dos distribuciones usan el mismo nombre; desinstale una |

## Siguiente paso

- [Contratos](../referencia/contratos.md#pack), con `revisar_regla` y el
  catálogo.
- [Verificar una versión](verificar-una-version.md), para comprobar lo que
  publica.
