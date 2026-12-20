# Escribir un adaptador

Para quien quiere que devkit escriba la configuración de un agente que no
lee `CLAUDE.md` ni `AGENTS.md`. Al terminar, `devkit apply` generará el
archivo de ese agente en cada proyecto que lo declare.

Antes, compruebe si [Usar AGENTS.md](usar-agents-md.md) le sirve. Codex,
Cursor, Copilot y otros ya leen ese formato.

Un adaptador es un módulo de Python que el motor llama en cada `status`,
`apply` y `save`. Requiere un proyecto ya sumado. El contrato completo está
en [Contratos](../referencia/contratos.md#adaptador).

1. [Escribir el módulo](#escribir-el-módulo)
2. [Registrarlo como entry point](#registrarlo-como-entry-point)
3. [Instalarlo junto al motor](#instalarlo-junto-al-motor)
4. [Activarlo en un proyecto](#activarlo-en-un-proyecto)

<div class="dk-etapa" markdown>

## Escribir el módulo

Al terminar este paso, tendrá `src/mi_agente/__init__.py`, que junta las
instrucciones y las reglas del proyecto en `MI-AGENTE.md`.

En las funciones, `etiqueta` es `global` o el nombre del proyecto.
`configuracion` es `devkit.toml` ya cargado, con las rutas de la máquina.

Declare el nombre, la versión del contrato y lo que el agente sabe cargar.

```python
"""Adaptador de ejemplo que junta las reglas del proyecto en MI-AGENTE.md."""

from pathlib import Path

from abitech_devkit.fs import disco
from abitech_devkit.maquina import expandir
from abitech_devkit.modelo import del_proyecto

NOMBRE = "mi-agente"
API_VERSION = 2
CAPACIDADES = frozenset()
```

Este agente recibe cada regla entera dentro de `MI-AGENTE.md`. No carga
reglas por ruta ni lee un índice, así que `CAPACIDADES` queda vacío.

Diga dónde va el archivo y qué contiene.

```python
def archivo(etiqueta: str, configuracion: dict) -> Path:
    return expandir(configuracion["proyectos"][etiqueta]["destino"]) / "MI-AGENTE.md"


def texto(etiqueta: str, configuracion: dict) -> bytes:
    modelo = del_proyecto(configuracion, etiqueta)
    partes = [modelo.instrucciones, *(regla.cuerpo for regla in modelo.reglas)]
    return "\n\n".join(p.strip() for p in partes if p.strip()).encode("utf-8") + b"\n"
```

Responda a cada verbo. `ejecutar` devuelve `True` si `status` halló
diferencias.

```python
def ejecutar(accion: str, etiqueta: str, configuracion: dict) -> bool:
    if etiqueta == "global" or accion == "save":
        return False
    destino, deseado = archivo(etiqueta, configuracion), texto(etiqueta, configuracion)
    distinto = not disco().existe(destino) or disco().leer(destino) != deseado
    if accion == "status":
        print(f"{etiqueta} (mi-agente): {'1 diferencia' if distinto else 'sin diferencias'}")
        return distinto
    if distinto:
        disco().escribir(destino, deseado)
    print(f"{etiqueta} (mi-agente): {'1 archivo generado' if distinto else 'sin cambios'}")
    return False
```

Quite lo suyo cuando el proyecto deja de usar el agente.

```python
def retirar(etiqueta: str, configuracion: dict) -> None:
    if etiqueta != "global" and disco().existe(destino := archivo(etiqueta, configuracion)):
        disco().borrar(destino)
```

Toda lectura y escritura pasa por `disco()`. Así `devkit plan` corre el
mismo código sobre un disco simulado y anuncia los cambios sin hacerlos.

</div>

<div class="dk-etapa" markdown>

## Registrarlo como entry point

Al terminar este paso, el motor encontrará el adaptador por su nombre.

En el `pyproject.toml` del paquete, el grupo `devkit.adaptadores` asocia
el nombre `mi-agente` con el módulo.

```toml
[project]
name = "mi-agente"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["abitechdev-devkit"]

[project.entry-points."devkit.adaptadores"]
mi-agente = "mi_agente"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

</div>

<div class="dk-etapa" markdown>

## Instalarlo junto al motor

Al terminar este paso, el adaptador estará en el mismo entorno que
`devkit`.

```bash
uv tool install --force abitechdev-devkit --with abitechdev-devkit-pack --with ./mi-agente
```

Sin el pack `estandar`, omita `--with abitechdev-devkit-pack`.

</div>

<div class="dk-etapa" markdown>

## Activarlo en un proyecto

Al terminar este paso, el proyecto tendrá `MI-AGENTE.md` generado desde su
repositorio de configuración.

En la tabla del proyecto, dentro de `devkit.toml`, sume la línea
`agentes`:

```toml title="devkit.toml (fragmento)" hl_lines="4"
[proyectos.mi-app]
modo = "privado"
extends = ["python-cli"]
agentes = ["claude", "mi-agente"]
```

```bash
devkit plan mi-app
devkit apply mi-app
```

Debería ver, en el plan y tras responder `s`:

```text
mi-app: 1 cambio
  crear: MI-AGENTE.md
  aviso: mi-agente no admite reglas por ruta; no recibe: rules/core, rules/tech
  aviso: mi-agente no admite hooks; no recibe: hooks
  aviso: mi-agente no admite skills; no recibe: skills/configuring-ai-setup, …
mi-app (mi-agente): 1 archivo generado
```

Los avisos nombran lo de la base de `~/.claude` que este agente no lee.

`devkit status mi-app` dice luego `mi-app (mi-agente): sin diferencias`.

</div>

??? detalle "Avisos del plan y retiro"

    - Cada capacidad que falta en `CAPACIDADES` da un aviso en el plan,
      con lo que el agente no recibe.
    - Con `indice_de_reglas`, el aviso de las reglas dice «las recibe como
      índice». Corresponde a un agente que lee un índice, como
      `agents-md`.
    - Al quitar `mi-agente` de `agentes`, el siguiente `apply` llama a
      `retirar`. El plan anuncia `borrar: MI-AGENTE.md` y `apply` lo
      respalda antes.

## Problemas frecuentes

| Síntoma | Causa y arreglo |
| --- | --- |
| `Agente sin adaptador en devkit.toml: mi-agente` | el paquete no está en el entorno de `devkit`; repita el paso 3 |
| `El adaptador mi-agente declara capacidades desconocidas` | `CAPACIDADES` usa un nombre fuera de la [lista](../referencia/contratos.md#adaptador) |
| `plan` no anuncia lo que `apply` escribe | el adaptador escribe con `open` o `Path.write_*`; use `disco()` |

## Siguiente paso

- [Contratos](../referencia/contratos.md#adaptador), con las funciones
  opcionales `validar` y `probar`.
- [Crear un pack](crear-un-pack.md), para repartir reglas junto al
  adaptador.
