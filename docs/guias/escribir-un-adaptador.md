# Escribir un adaptador

Para quien quiere que `devkit` escriba la configuración en el formato de
otro agente de IA. Un adaptador es un módulo de Python que el motor
llama en cada `status`, `apply` y `pull`.

## Requisitos

- Un repositorio central que ya restaura proyectos
  ([tutorial](../tutoriales/primer-repositorio-central.md)).
- El contrato que debe cumplir figura en
  [Contratos](../referencia/contratos.md#adaptador).

## 1. El módulo

El ejemplo junta las instrucciones y las reglas del proyecto en
`MI-AGENTE.md`. `src/mi_agente/__init__.py`:

```python
"""Adaptador de ejemplo que junta las reglas del proyecto en MI-AGENTE.md."""

from pathlib import Path

from abitech_devkit.config import expandir
from abitech_devkit.fs import disco
from abitech_devkit.modelo import del_proyecto

NOMBRE = "mi-agente"
API_VERSION = 1
CAPACIDADES = frozenset({"indice_de_reglas"})


def archivo(etiqueta: str, configuracion: dict) -> Path:
    return expandir(configuracion["projects"][etiqueta]["destino"]) / "MI-AGENTE.md"


def texto(etiqueta: str, configuracion: dict) -> bytes:
    modelo = del_proyecto(configuracion, etiqueta)
    partes = [modelo.instrucciones, *(regla.cuerpo for regla in modelo.reglas)]
    return "\n\n".join(p.strip() for p in partes if p.strip()).encode("utf-8") + b"\n"


def ejecutar(accion: str, etiqueta: str, configuracion: dict) -> bool:
    if etiqueta == "global" or accion == "guardar":
        return False
    destino, deseado = archivo(etiqueta, configuracion), texto(etiqueta, configuracion)
    distinto = not disco().existe(destino) or disco().leer(destino) != deseado
    if accion == "estado":
        print(f"{etiqueta} (mi-agente): {'1 diferencias' if distinto else 'sin diferencias'}")
        return distinto
    if distinto:
        disco().escribir(destino, deseado)
    print(f"{etiqueta} (mi-agente): {int(distinto)} archivos generados")
    return False


def retirar(etiqueta: str, configuracion: dict) -> None:
    if etiqueta != "global" and disco().existe(destino := archivo(etiqueta, configuracion)):
        disco().borrar(destino)
```

Toda lectura y escritura pasa por `disco()`. Así `devkit plan` corre el
mismo código sobre un disco simulado y anuncia los cambios sin hacerlos.

## 2. El registro

`pyproject.toml`:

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

## 3. Instalarlo y activarlo

```bash
uv tool install --force git+https://github.com/abitech-dev/abitech-devkit-cli@v0.2.0a10 --with ./mi-agente
```

En el proyecto de `devkit.toml`:

```toml
agentes = ["claude", "mi-agente"]
```

## Comprobar

```bash
devkit apply mi-app --si
devkit status mi-app
```

```text
mi-app (mi-agente): 1 archivos generados
...
mi-app (mi-agente): sin diferencias
```

`plan` avisa «mi-agente no carga reglas por ruta; las recibe como
índice», porque `CAPACIDADES` no incluye `reglas_por_ruta`. Al quitar
`mi-agente` de `agentes`, el siguiente `apply` llama a `retirar` y el plan
anuncia `borrar: MI-AGENTE.md`.

## Problemas frecuentes

| Síntoma | Causa y arreglo |
| --- | --- |
| `Agente sin adaptador en devkit.toml: mi-agente` | el paquete no está en el entorno de `devkit`; repita el paso 3 |
| `El adaptador mi-agente declara capacidades desconocidas` | `CAPACIDADES` usa un nombre fuera de la [lista](../referencia/contratos.md#adaptador) |
| `plan` no anuncia lo que `apply` escribe | el adaptador escribe con `open` o `Path.write_*`; use `disco()` |
