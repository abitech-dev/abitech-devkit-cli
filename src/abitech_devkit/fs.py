"""Archivos administrados: listado, comparación y espejo."""

import shutil
from pathlib import Path

IGNORADOS = {"__pycache__", ".DS_Store", "Thumbs.db"}


def archivos(base: Path, rutas: list[str], fuera: set[str] = frozenset()) -> set[str]:
    """Rutas relativas de los archivos administrados bajo `base`."""
    encontrados = set()
    for ruta in rutas:
        objetivo = base / ruta
        candidatos = [objetivo] if objetivo.is_file() else (objetivo.rglob("*") if objetivo.is_dir() else [])
        for archivo in candidatos:
            if archivo.is_file() and not IGNORADOS & set(archivo.parts):
                relativa = archivo.relative_to(base).as_posix()
                if relativa not in fuera:
                    encontrados.add(relativa)
    return encontrados


def contenido(archivo: Path) -> bytes:
    """Los bytes del archivo con fin de línea LF, como los guarda git."""
    return archivo.read_bytes().replace(b"\r\n", b"\n")


def mismo_contenido(uno: Path, otro: Path) -> bool:
    return contenido(uno) == contenido(otro)


def diferencias(origen: Path, destino: Path, rutas: list[str], fuera: set[str] = frozenset()) -> dict:
    en_origen, en_destino = archivos(origen, rutas, fuera), archivos(destino, rutas, fuera)
    distintos = [r for r in sorted(en_origen & en_destino)
                 if not mismo_contenido(origen / r, destino / r)]
    return {"solo en el origen": sorted(en_origen - en_destino),
            "solo en el destino": sorted(en_destino - en_origen),
            "distintos": distintos}


def espejar(origen: Path, destino: Path, rutas: list[str], fuera: set[str] = frozenset()) -> int:
    """Deja `destino` igual a `origen` dentro de las rutas administradas."""
    cambios = diferencias(origen, destino, rutas, fuera)
    for relativa in cambios["solo en el destino"]:
        (destino / relativa).unlink()
    for relativa in cambios["solo en el origen"] + cambios["distintos"]:
        (destino / relativa).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origen / relativa, destino / relativa)
    for ruta in rutas:
        carpeta = destino / ruta
        if carpeta.is_dir():
            for vacia in sorted(carpeta.rglob("*"), reverse=True):
                if vacia.is_dir() and not any(vacia.iterdir()):
                    vacia.rmdir()
    return sum(len(v) for v in cambios.values())
