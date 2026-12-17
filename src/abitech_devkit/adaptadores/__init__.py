"""Un módulo por agente de IA; cada uno escribe la misma fuente a su manera.

Un adaptador es un módulo que un paquete registra en el grupo de *entry
points* `devkit.adaptadores`, con el nombre del agente. Declara este contrato.

    NOMBRE        el del agente en `devkit.toml`.
    API_VERSION   la versión del contrato que cumple.
    CAPACIDADES   lo que el agente sabe cargar, de `CAPACIDADES`.
    ejecutar(accion, etiqueta, configuracion) -> bool
                  `accion` es estado, guardar o restaurar; devuelve True si
                  `estado` halló diferencias. Lee y escribe por `fs.disco()`.
    retirar(etiqueta, configuracion)
                  opcional; quita lo suyo cuando el destino deja el agente.
    validar(configuracion, etiqueta) -> bool
                  opcional; `check` lo corre y True es que halló errores.
    probar(configuracion, etiqueta, opciones) -> bool
                  opcional; `test` lo corre y True es que falló un caso.

El motor rechaza un adaptador de otra `API_VERSION` o que no cumple el
contrato. Los agentes de cada destino se declaran con `agentes` en `devkit.toml`: el
proyecto hereda los de `global` y puede cambiarlos.
"""

from collections.abc import Callable
from importlib.metadata import EntryPoint, entry_points
from types import ModuleType
from typing import Any, cast

from abitech_devkit.errores import DevkitError

GRUPO = "devkit.adaptadores"
API_VERSION = 1
POR_DEFECTO = ["claude"]
CAPACIDADES = frozenset({"reglas_por_ruta", "indice_de_reglas", "skills", "hooks", "subagentes"})
# La primera carpeta de una ruta de la base y la capacidad que pide.
PIEZAS = {"rules": "reglas_por_ruta", "skills": "skills", "hooks": "hooks", "agents": "subagentes"}
NOMBRES = {"reglas_por_ruta": "reglas por ruta", "skills": "skills", "hooks": "hooks", "subagentes": "subagentes"}


def activos(configuracion: dict[str, Any], etiqueta: str) -> list[str]:
    de_la_base = configuracion["global"].get("agentes", POR_DEFECTO)
    if etiqueta == "global":
        return cast(list[str], de_la_base)
    return cast(list[str], configuracion["projects"][etiqueta].get("agentes", de_la_base))


def funciones(configuracion: dict[str, Any], etiqueta: str, nombre: str) -> list[Callable[..., bool]]:
    """La función opcional `nombre` de cada agente activo que la declara."""
    return [funcion for agente in activos(configuracion, etiqueta)
            if (funcion := getattr(modulo(agente), nombre, None))]


def inactivos(configuracion: dict[str, Any], etiqueta: str) -> list[str]:
    """Los agentes instalados que el destino no usa; lo suyo se retira al restaurar."""
    return [a for a in instalados() if a not in activos(configuracion, etiqueta)]


def avisos(configuracion: dict[str, Any], etiqueta: str) -> list[str]:
    """Lo de la base que un agente activo no carga, para no omitirlo en silencio."""
    lineas = []
    for agente in activos(configuracion, etiqueta):
        capacidades, faltan = modulo(agente).CAPACIDADES, dict[str, list[str]]()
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


def paquete(punto: EntryPoint) -> str:
    dist = getattr(punto, "dist", None)
    return dist.name if dist else punto.value


def registrados() -> dict[str, EntryPoint]:
    """Cada adaptador instalado con su *entry point*; un nombre repetido es error."""
    puntos: dict[str, EntryPoint] = {}
    for punto in entry_points(group=GRUPO):
        if punto.name in puntos:
            raise DevkitError(f"Dos paquetes registran el adaptador {punto.name} "
                             f"({paquete(puntos[punto.name])} y {paquete(punto)}); desinstale uno.")
        puntos[punto.name] = punto
    return puntos


def instalados() -> list[str]:
    return sorted(registrados())


def validar_contrato(nombre: str, cargado: ModuleType, origen: str) -> None:
    for atributo in ("NOMBRE", "API_VERSION", "CAPACIDADES", "ejecutar"):
        if not hasattr(cargado, atributo):
            raise DevkitError(f"El adaptador {nombre} no declara {atributo} (paquete {origen}).")
    if cargado.NOMBRE != nombre:
        raise DevkitError(f"El adaptador {nombre} se registra con NOMBRE «{cargado.NOMBRE}» (paquete {origen}).")
    if cargado.API_VERSION != API_VERSION:
        raise DevkitError(f"El adaptador {nombre} cumple la versión {cargado.API_VERSION} del contrato y este "
                         f"devkit admite la {API_VERSION}; instale una versión de {origen} o de devkit que coincida.")
    desconocidas = sorted(set(cargado.CAPACIDADES) - CAPACIDADES)
    if desconocidas:
        raise DevkitError(f"El adaptador {nombre} declara capacidades desconocidas: {', '.join(desconocidas)} "
                         f"(paquete {origen}).")


def modulo(nombre: str) -> ModuleType:
    """El adaptador instalado con ese nombre, tras revisar su contrato."""
    puntos = registrados()
    if nombre not in puntos:
        raise DevkitError(f"Agente sin adaptador en devkit.toml: {nombre}; instalados: {', '.join(sorted(puntos))}.")
    cargado = puntos[nombre].load()
    validar_contrato(nombre, cargado, paquete(puntos[nombre]))
    return cast(ModuleType, cargado)
