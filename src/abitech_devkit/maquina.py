"""Lo que cambia de una máquina a otra, en `machine.toml`.

Guarda dónde está el repositorio central, dónde está clonado cada
proyecto y los espejos de la base. Así los repositorios de configuración
no llevan rutas de una máquina.
"""

import json
import os
import tomllib
from pathlib import Path

from abitech_devkit.errores import DevkitError
from abitech_devkit.fs import escribir_atomico

VARIABLE_DEL_CENTRAL = "DEVKIT_CENTRAL"


def ruta() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "devkit" / "machine.toml"


def leer(archivo: Path | None = None) -> dict:
    archivo = archivo or ruta()
    if not archivo.exists():
        return {}
    with archivo.open("rb") as entrada:
        return tomllib.load(entrada)


def expandir(texto: str) -> Path:
    return Path(os.path.expanduser(texto)).resolve()


def configuracion_de(carpeta: Path) -> dict:
    """`devkit.toml` de la carpeta, su `devkit.json` si aún no migró, o nada."""
    toml, anterior = carpeta / "devkit.toml", carpeta / "devkit.json"
    if toml.is_file():
        return tomllib.loads(toml.read_text(encoding="utf-8"))
    if anterior.is_file():
        return json.loads(anterior.read_text(encoding="utf-8"))
    return {}


def es_central(carpeta: Path) -> bool:
    """Un repositorio de organización con `[global]` también es central."""
    return "global" in configuracion_de(carpeta)


def no_es_central(carpeta: Path) -> str:
    return f"{carpeta} no es un repositorio central: a su devkit.toml le falta [global]."


def ubicar_central(maquina: dict, desde: Path, indicada: str | None = None) -> Path:
    """La opción `--central`, la variable de entorno, `machine.toml` o la carpeta actual."""
    for candidata in (indicada, os.environ.get(VARIABLE_DEL_CENTRAL), maquina.get("central")):
        if candidata:
            carpeta = expandir(candidata)
            if not es_central(carpeta):
                raise DevkitError(no_es_central(carpeta))
            return carpeta
    for carpeta in (desde.resolve(), *desde.resolve().parents):
        if es_central(carpeta):
            return carpeta
    raise DevkitError(f"No se encuentra el repositorio central. Clónelo y súmelo con `devkit join <ruta>`, "
                     f"que lo anota en {ruta()}, o indíquelo con {VARIABLE_DEL_CENTRAL} o --central.")


def unir(central: Path, archivo: Path) -> None:
    """Anota el central en `machine.toml` sin tocar el resto del archivo."""
    central = central.resolve()
    if not es_central(central):
        raise DevkitError(no_es_central(central))
    actual = leer(archivo).get("central")
    if actual and expandir(actual) == central:
        return
    if actual:
        raise DevkitError(f"Esta máquina ya usa {actual} como central. Cámbielo en {archivo} "
                         f"si quiere usar {central}.")
    previo = archivo.read_text(encoding="utf-8") if archivo.exists() else ""
    # Una clave suelta va antes de toda tabla; al inicio siempre es válida.
    linea = f"central = {json.dumps(central.as_posix(), ensure_ascii=False)}\n"
    escribir_atomico(archivo, (linea + (f"\n{previo}" if previo else "")).encode("utf-8"))


def aplicar(configuracion: dict, maquina: dict) -> list[str]:
    """Pisa las rutas de `devkit.toml` con las de esta máquina.

    Devuelve los proyectos sin destino, que siguen en la configuración para
    validarla pero no se sincronizan.
    """
    destinos = maquina.get("destinos", {})
    if "global" in destinos:
        configuracion["global"]["destino"] = destinos["global"]
    if "espejos" in maquina:
        configuracion["global"]["espejos"] = maquina["espejos"]
    for etiqueta, destino in destinos.items():
        if etiqueta in configuracion["projects"]:
            configuracion["projects"][etiqueta]["destino"] = destino
    desconocidos = sorted(set(destinos) - set(configuracion["projects"]) - {"global"})
    if desconocidos:
        print(f"{ruta()}: destinos de proyectos que no existen: {', '.join(desconocidos)}")
    return sorted(e for e, p in configuracion["projects"].items() if "destino" not in p)
