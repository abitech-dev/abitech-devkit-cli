"""Packs de contenido: la base, la biblioteca, los perfiles y lo de cada agente.

Un pack es un módulo que un paquete registra en el grupo de *entry points*
`devkit.packs`, con su nombre. Declara este contrato.

    NOMBRE        el del pack en `paquetes` de `devkit.toml`.
    API_VERSION   la versión del contrato que cumple.
    RAIZ          carpeta con `global/`, `library/`, `profiles/` y `agents/`.

Solo se usan los packs que `paquetes` declara: sus hooks corren en la
máquina. Las carpetas del repositorio central van por encima de los packs.
"""

import sysconfig
from importlib.metadata import EntryPoint, entry_points
from pathlib import Path

from abitech_devkit.errores import DevkitError

GRUPO = "devkit.packs"
API_VERSION = 1


def paquete(punto: EntryPoint) -> str:
    dist = getattr(punto, "dist", None)
    return dist.name if dist else punto.value


def registrados() -> dict[str, EntryPoint]:
    """Cada pack instalado con su *entry point*; un nombre repetido es error."""
    puntos: dict[str, EntryPoint] = {}
    for punto in entry_points(group=GRUPO):
        if punto.name in puntos:
            raise DevkitError(f"Dos paquetes registran el pack {punto.name} "
                             f"({paquete(puntos[punto.name])} y {paquete(punto)}); desinstale uno.")
        puntos[punto.name] = punto
    return puntos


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


def raices(nombres: list[str]) -> list[Path]:
    """La carpeta de cada pack declarado, en el orden de `paquetes`."""
    puntos = registrados()
    faltan = [n for n in nombres if n not in puntos]
    if faltan:
        instalados = ", ".join(sorted(puntos)) or "ninguno"
        raise DevkitError(f"Pack sin instalar en devkit.toml: {', '.join(faltan)}; instalados: {instalados}.")
    return [raiz(nombre, puntos[nombre]) for nombre in nombres]
