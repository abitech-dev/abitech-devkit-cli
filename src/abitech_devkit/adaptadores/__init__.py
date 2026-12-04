"""Un módulo por agente de IA; cada uno escribe la misma fuente a su manera.

Cada adaptador expone `ejecutar(accion, etiqueta, configuracion) -> bool`, con
`accion` en estado, guardar o restaurar, y devuelve True si `estado` halló
diferencias. Los agentes de cada destino se declaran con `agentes` en
`devkit.json`: el proyecto hereda los de `global` y puede cambiarlos.
"""

import importlib
from types import ModuleType

POR_DEFECTO = ["claude"]
CONOCIDOS = ["claude", "codex"]


def activos(configuracion: dict, etiqueta: str) -> list[str]:
    de_la_base = configuracion["global"].get("agentes", POR_DEFECTO)
    if etiqueta == "global":
        return de_la_base
    return configuracion["projects"][etiqueta].get("agentes", de_la_base)


def inactivos(configuracion: dict, etiqueta: str) -> list[str]:
    """Los agentes conocidos que el destino no usa; lo suyo se retira al restaurar."""
    return [a for a in CONOCIDOS if a not in activos(configuracion, etiqueta)]


def modulo(nombre: str) -> ModuleType:
    try:
        return importlib.import_module(f"abitech_devkit.adaptadores.{nombre}")
    except ModuleNotFoundError:
        raise SystemExit(f"Agente desconocido en devkit.json: {nombre}") from None
