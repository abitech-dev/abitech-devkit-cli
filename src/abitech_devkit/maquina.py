"""Lo que cambia de una máquina a otra, en `machine.toml`.

Guarda dónde está el repositorio central, dónde está clonado cada
proyecto y los espejos de la base. Así los repositorios de configuración
no llevan rutas de una máquina.
"""

import os
import tomllib
from pathlib import Path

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


def es_central(carpeta: Path) -> bool:
    return (carpeta / "devkit.json").is_file() and (carpeta / "global").is_dir()


def ubicar_central(maquina: dict, desde: Path, indicada: str | None = None) -> Path:
    """La opción `--central`, la variable de entorno, `machine.toml` o la carpeta actual."""
    for candidata in (indicada, os.environ.get(VARIABLE_DEL_CENTRAL), maquina.get("central")):
        if candidata:
            carpeta = expandir(candidata)
            if not es_central(carpeta):
                raise SystemExit(f"{carpeta} no es un repositorio central: le faltan devkit.json o global/.")
            return carpeta
    for carpeta in (desde.resolve(), *desde.resolve().parents):
        if es_central(carpeta):
            return carpeta
    raise SystemExit(f"No se encuentra el repositorio central. Indíquelo con `central = \"<ruta>\"` "
                     f"en {ruta()}, con {VARIABLE_DEL_CENTRAL} o con --central.")


def aplicar(configuracion: dict, maquina: dict) -> list[str]:
    """Pisa las rutas de `devkit.json` con las de esta máquina y devuelve los proyectos sin destino."""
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
    sin_destino = sorted(e for e, p in configuracion["projects"].items() if "destino" not in p)
    for etiqueta in sin_destino:
        del configuracion["projects"][etiqueta]
    return sin_destino
