"""Un módulo por agente de IA; cada uno escribe la misma fuente a su manera.

Cada adaptador declara este contrato.

    NOMBRE        el del agente en `devkit.json`.
    API_VERSION   la versión del contrato que cumple.
    CAPACIDADES   lo que el agente sabe cargar, de `CAPACIDADES`.
    ejecutar(accion, etiqueta, configuracion) -> bool
                  `accion` es estado, guardar o restaurar; devuelve True si
                  `estado` halló diferencias. Lee y escribe por `fs.disco()`.
    retirar(etiqueta, configuracion)
                  opcional; quita lo suyo cuando el destino deja el agente.

Los agentes de cada destino se declaran con `agentes` en `devkit.json`: el
proyecto hereda los de `global` y puede cambiarlos.
"""

import importlib
from types import ModuleType

API_VERSION = 1
POR_DEFECTO = ["claude"]
CONOCIDOS = ["claude", "codex"]
CAPACIDADES = frozenset({"reglas_por_ruta", "indice_de_reglas", "skills", "hooks", "subagentes"})
# La primera carpeta de una ruta de la base y la capacidad que pide.
PIEZAS = {"rules": "reglas_por_ruta", "skills": "skills", "hooks": "hooks", "agents": "subagentes"}
NOMBRES = {"reglas_por_ruta": "reglas por ruta", "skills": "skills", "hooks": "hooks", "subagentes": "subagentes"}


def activos(configuracion: dict, etiqueta: str) -> list[str]:
    de_la_base = configuracion["global"].get("agentes", POR_DEFECTO)
    if etiqueta == "global":
        return de_la_base
    return configuracion["projects"][etiqueta].get("agentes", de_la_base)


def inactivos(configuracion: dict, etiqueta: str) -> list[str]:
    """Los agentes conocidos que el destino no usa; lo suyo se retira al restaurar."""
    return [a for a in CONOCIDOS if a not in activos(configuracion, etiqueta)]


def avisos(configuracion: dict, etiqueta: str) -> list[str]:
    """Lo de la base que un agente activo no carga, para no omitirlo en silencio."""
    lineas = []
    for agente in activos(configuracion, etiqueta):
        capacidades, faltan = modulo(agente).CAPACIDADES, {}
        for ruta in configuracion["global"]["rutas"]:
            capacidad = PIEZAS.get(ruta.split("/", 1)[0])
            if capacidad and capacidad not in capacidades:
                faltan.setdefault(capacidad, []).append(ruta)
        for capacidad, rutas in faltan.items():
            if capacidad == "reglas_por_ruta" and "indice_de_reglas" in capacidades:
                lineas.append(f"{agente} no carga reglas por ruta; las recibe como índice")
            else:
                lineas.append(f"{agente} no admite {NOMBRES[capacidad]}; no recibe: {', '.join(rutas)}")
    return lineas


def modulo(nombre: str) -> ModuleType:
    try:
        return importlib.import_module(f"abitech_devkit.adaptadores.{nombre}")
    except ModuleNotFoundError:
        raise SystemExit(f"Agente desconocido en devkit.json: {nombre}") from None
