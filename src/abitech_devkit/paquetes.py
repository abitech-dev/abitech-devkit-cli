"""Packs con la base, la biblioteca, los perfiles y lo de cada agente.

Cada pack cumple el contrato de `docs/referencia/contratos.md`. Solo se usan
los que declara `paquetes`, porque sus hooks corren en la máquina.
"""

import sysconfig
from collections.abc import Callable, Iterable
from importlib.metadata import EntryPoint, entry_points
from pathlib import Path
from typing import Any

from abitech_devkit.errores import DevkitError

GRUPO = "devkit.packs"
API_VERSION = 1


def paquete(punto: EntryPoint) -> str:
    dist = getattr(punto, "dist", None)
    return dist.name if dist else punto.value


def por_nombre(registrados: Iterable[EntryPoint], tipo: str) -> dict[str, EntryPoint]:
    """Cada *entry point* por su nombre; un nombre repetido es error."""
    puntos: dict[str, EntryPoint] = {}
    for punto in registrados:
        if punto.name in puntos:
            raise DevkitError(f"Dos paquetes registran el {tipo} {punto.name} "
                             f"({paquete(puntos[punto.name])} y {paquete(punto)}); desinstale uno.")
        puntos[punto.name] = punto
    return puntos


def registrados() -> dict[str, EntryPoint]:
    """Cada pack instalado con su *entry point*."""
    return por_nombre(entry_points(group=GRUPO), "pack")


def raiz(nombre: str, punto: EntryPoint) -> Path:
    """La carpeta del pack, tras revisar su contrato."""
    cargado, origen = punto.load(), paquete(punto)
    for atributo in ("NOMBRE", "API_VERSION", "RAIZ"):
        if not hasattr(cargado, atributo):
            raise DevkitError(f"El pack {nombre} no declara {atributo} (paquete {origen}).")
    if cargado.NOMBRE != nombre:
        raise DevkitError(f"El pack {nombre} se registra con NOMBRE «{cargado.NOMBRE}» (paquete {origen}).")
    if cargado.API_VERSION != API_VERSION:
        raise DevkitError(f"El pack {nombre} cumple la versión {cargado.API_VERSION} del contrato y este "
                         f"devkit admite la {API_VERSION}; instale una versión de {origen} o de devkit que coincida.")
    return Path(cargado.RAIZ)


def es_copia_instalada(raiz: Path) -> bool:
    """Un pack bajo site-packages lo reemplaza la próxima versión; uno
    instalado en modo editable vive en su repositorio."""
    instalaciones = {Path(sysconfig.get_paths()[clave]).resolve() for clave in ("purelib", "platlib")}
    return any(raiz.resolve().is_relative_to(carpeta) for carpeta in instalaciones)


def funciones(nombres: list[str], nombre: str) -> list[Callable[..., Any]]:
    """La función opcional `nombre` de cada pack declarado que la trae, en su orden."""
    puntos = registrados()
    return [funcion for pack in nombres if pack in puntos
            if callable(funcion := getattr(puntos[pack].load(), nombre, None))]


def raices(nombres: list[str]) -> list[Path]:
    """La carpeta de cada pack declarado, en el orden de `paquetes`."""
    puntos = registrados()
    faltan = [n for n in nombres if n not in puntos]
    if faltan:
        instalados = ", ".join(sorted(puntos)) or "ninguno"
        raise DevkitError(f"Pack sin instalar en devkit.toml: {', '.join(faltan)}; instalados: {instalados}.")
    return [raiz(nombre, puntos[nombre]) for nombre in nombres]
