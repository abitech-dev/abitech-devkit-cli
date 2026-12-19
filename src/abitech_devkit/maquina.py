"""Lo que cambia de una máquina a otra, en `machine.toml`.

Guarda el central, la carpeta de cada proyecto y los espejos de la base,
para que los repositorios de configuración no lleven rutas de una máquina.
"""

import json
import os
import re
from collections.abc import Set as AbstractSet
from pathlib import Path
from typing import Any

from abitech_devkit.errores import DevkitError, datos_de_toml, sin_bom
from abitech_devkit.fs import escribir_atomico

VARIABLE_DEL_CENTRAL = "DEVKIT_CENTRAL"
CLAVE_SIMPLE = re.compile(r"^[A-Za-z0-9_-]+$")


def ruta() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "devkit" / "machine.toml"


def leer(archivo: Path | None = None) -> dict[str, Any]:
    archivo = archivo or ruta()
    if not archivo.exists():
        return {}
    return datos_de_toml(archivo.read_text(encoding="utf-8"), archivo)


def expandir(texto: str) -> Path:
    return Path(os.path.expanduser(texto)).resolve()


def configuracion_de(carpeta: Path) -> dict[str, Any]:
    """`devkit.toml` de la carpeta, o nada."""
    toml = carpeta / "devkit.toml"
    return datos_de_toml(toml.read_text(encoding="utf-8"), toml) if toml.is_file() else {}


def es_central(carpeta: Path) -> bool:
    """Un repositorio de organización con `[global]` también es central."""
    return "global" in configuracion_de(carpeta)


def no_es_central(carpeta: Path) -> str:
    return f"{carpeta} no sirve como repositorio de configuración principal, porque a su devkit.toml le falta [global]."


def ubicar_central(maquina: dict[str, Any], desde: Path, indicada: str | None = None) -> Path:
    """El central según `--central`, el entorno, `machine.toml` o la carpeta actual."""
    for candidata in (indicada, os.environ.get(VARIABLE_DEL_CENTRAL), maquina.get("central")):
        if candidata:
            carpeta = expandir(candidata)
            if not es_central(carpeta):
                raise DevkitError(no_es_central(carpeta))
            return carpeta
    for carpeta in (desde.resolve(), *desde.resolve().parents):
        if es_central(carpeta):
            return carpeta
    raise DevkitError(f"No se encuentra el repositorio de configuración. Clónelo y súmelo con `devkit join <ruta>`, "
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
        raise DevkitError(f"Esta máquina ya usa {actual} como repositorio principal. Cámbielo en {archivo} "
                         f"si quiere usar {central}.")
    previo = archivo.read_text(encoding="utf-8") if archivo.exists() else ""
    # Una clave suelta va antes de toda tabla; al inicio siempre es válida.
    linea = f"central = {json.dumps(central.as_posix(), ensure_ascii=False)}\n"
    escribir_atomico(archivo, (linea + (f"\n{previo}" if previo else "")).encode("utf-8"))


def nombre_de_organizacion(repositorio: Path) -> str:
    """`acme-devkit-config` es la organización `acme`."""
    return repositorio.name.removesuffix("-devkit-config") or repositorio.name


def sumar_organizacion(repositorio: Path, archivo: Path) -> None:
    """Anota otra organización en `machine.toml`, junto a la principal."""
    repositorio = repositorio.resolve()
    if not configuracion_de(repositorio):
        raise DevkitError(f"{repositorio} no tiene devkit.toml y no es un repositorio de configuración.")
    actuales = leer(archivo).get("organizaciones", {})
    if any(expandir(carpeta) == repositorio for carpeta in actuales.values()):
        return
    nombre = nombre_de_organizacion(repositorio)
    if nombre in actuales:
        raise DevkitError(f"Esta máquina ya tiene la organización {nombre} en {actuales[nombre]}.")
    anotar(archivo, "organizaciones", nombre, repositorio.as_posix())


def clave_toml(clave: str) -> str:
    """La clave tal cual si TOML la admite sin comillas; si no, entre comillas."""
    return clave if CLAVE_SIMPLE.match(clave) else json.dumps(clave, ensure_ascii=False)


def anotar(archivo: Path, tabla: str, clave: str, valor: str) -> None:
    """Agrega `clave = valor` a una tabla de `machine.toml` sin tocar lo demás."""
    linea = f"{clave_toml(clave)} = {json.dumps(valor, ensure_ascii=False)}\n"
    texto = sin_bom(archivo.read_text(encoding="utf-8")) if archivo.exists() else ""
    encabezado = re.search(rf"^\[{re.escape(tabla)}\][ \t]*\r?\n", texto, re.MULTILINE)
    if encabezado:
        texto = texto[:encabezado.end()] + linea + texto[encabezado.end():]
    else:
        texto = texto.rstrip("\n") + ("\n\n" if texto else "") + f"[{tabla}]\n" + linea
    escribir_atomico(archivo, texto.encode("utf-8"))


def aplicar(configuracion: dict[str, Any], maquina: dict[str, Any], conocidos: AbstractSet[str] = frozenset()) -> list[str]:
    """Pone las rutas de esta máquina; `global` pisa el `destino` de `devkit.toml`.

    Devuelve los proyectos sin destino, que se validan pero no se sincronizan.
    `conocidos` los declara algún repositorio de la máquina, cargado o no.
    """
    destinos = maquina.get("destinos", {})
    if "global" in destinos:
        configuracion["global"]["destino"] = destinos["global"]
    if "espejos" in maquina:
        configuracion["global"]["espejos"] = maquina["espejos"]
    for etiqueta, destino in destinos.items():
        if etiqueta in configuracion["proyectos"]:
            configuracion["proyectos"][etiqueta]["destino"] = destino
    desconocidos = sorted(set(destinos) - set(configuracion["proyectos"]) - conocidos - {"global"})
    if desconocidos:
        print(f"{ruta()}: destinos de proyectos que no existen: {', '.join(desconocidos)}")
    return sorted(e for e, p in configuracion["proyectos"].items() if "destino" not in p)
