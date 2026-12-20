"""El disco del motor y el listado, la comparación y el espejo de lo administrado.

Todo acceso a un destino pasa por `disco()`. En `simulado()` las escrituras
quedan en memoria, así que `apply` da el plan sin tocar nada.
"""

import os
import shutil
import subprocess
import uuid
from collections.abc import Callable, Iterator
from collections.abc import Set as AbstractSet
from contextlib import contextmanager
from pathlib import Path
from typing import Any

IGNORADOS = {"__pycache__", ".DS_Store", "Thumbs.db"}


class Disco:
    """El sistema de archivos real."""

    def existe(self, ruta: Path) -> bool:
        return ruta.exists()

    def es_archivo(self, ruta: Path) -> bool:
        return ruta.is_file()

    def es_carpeta(self, ruta: Path) -> bool:
        return ruta.is_dir()

    def leer(self, ruta: Path) -> bytes:
        return ruta.read_bytes()

    def escribir(self, ruta: Path, datos: bytes) -> None:
        escribir_atomico(ruta, datos)

    def copiar(self, origen: Path, destino: Path) -> None:
        reemplazar(destino, lambda temporal: shutil.copy2(origen, temporal))

    def borrar(self, ruta: Path) -> None:
        ruta.unlink()

    def debajo(self, carpeta: Path) -> list[Path]:
        """Archivos y carpetas bajo `carpeta`, a cualquier profundidad."""
        return list(carpeta.rglob("*")) if carpeta.is_dir() else []

    def hijos(self, carpeta: Path) -> list[Path]:
        return list(carpeta.iterdir()) if carpeta.is_dir() else []

    def quitar_carpeta(self, carpeta: Path) -> None:
        carpeta.rmdir()

    def quitar_arbol(self, carpeta: Path) -> None:
        shutil.rmtree(carpeta)

    def quitar_vacias(self, carpeta: Path) -> None:
        """Quita las carpetas vacías bajo `carpeta`, de la más honda a la más alta."""
        for vacia in sorted(self.debajo(carpeta), reverse=True):
            if vacia.is_dir() and not any(vacia.iterdir()):
                vacia.rmdir()

    def ejecutar(self, comando: list[str]) -> None:
        subprocess.run(comando, capture_output=True, check=False)

    def hacer_ejecutable(self, ruta: Path) -> None:
        """En Windows no hay bit de ejecución y `chmod` no hace nada."""
        ruta.chmod(ruta.stat().st_mode | 0o111)


class DiscoSimulado(Disco):
    """Lee del disco real con las escrituras propias encima; no escribe nada.

    Las carpetas no se quitan, porque solo cuentan los archivos.
    """

    def __init__(self) -> None:
        self.escrituras: dict[Path, bytes | None] = {}
        self.comandos: list[list[str]] = []

    @staticmethod
    def clave(ruta: Path) -> Path:
        return Path(os.path.abspath(ruta))

    def creados_bajo(self, carpeta: Path) -> list[Path]:
        carpeta = self.clave(carpeta)
        return [r for r, datos in self.escrituras.items() if datos is not None and carpeta in r.parents]

    def es_archivo(self, ruta: Path) -> bool:
        clave = self.clave(ruta)
        return self.escrituras[clave] is not None if clave in self.escrituras else ruta.is_file()

    def es_carpeta(self, ruta: Path) -> bool:
        return not self.es_archivo(ruta) and (ruta.is_dir() or bool(self.creados_bajo(ruta)))

    def existe(self, ruta: Path) -> bool:
        return self.es_archivo(ruta) or self.es_carpeta(ruta)

    def leer(self, ruta: Path) -> bytes:
        clave = self.clave(ruta)
        if clave not in self.escrituras:
            return ruta.read_bytes()
        datos = self.escrituras[clave]
        if datos is None:
            raise FileNotFoundError(ruta)
        return datos

    def escribir(self, ruta: Path, datos: bytes) -> None:
        self.escrituras[self.clave(ruta)] = datos

    def copiar(self, origen: Path, destino: Path) -> None:
        self.escribir(destino, self.leer(origen))

    def borrar(self, ruta: Path) -> None:
        if not self.es_archivo(ruta):
            raise FileNotFoundError(ruta)
        self.escrituras[self.clave(ruta)] = None

    def debajo(self, carpeta: Path) -> list[Path]:
        base = self.clave(carpeta)
        reales = [base / r.relative_to(carpeta) for r in super().debajo(carpeta)]
        creados = self.creados_bajo(carpeta)
        carpetas = {p for r in creados for p in r.parents if base in p.parents}
        vistos = {r for r in reales if self.escrituras.get(r, b"") is not None} | set(creados) | carpetas
        return [carpeta / r.relative_to(base) for r in sorted(vistos)]

    def hijos(self, carpeta: Path) -> list[Path]:
        base = self.clave(carpeta)
        reales = {base / r.name for r in super().hijos(carpeta)}
        vistos = {r for r in reales if self.escrituras.get(r, b"") is not None}
        vistos |= {base / r.relative_to(base).parts[0] for r in self.creados_bajo(carpeta)}
        return [carpeta / r.name for r in sorted(vistos)]

    def quitar_carpeta(self, carpeta: Path) -> None:
        pass

    def quitar_arbol(self, carpeta: Path) -> None:
        pass

    def quitar_vacias(self, carpeta: Path) -> None:
        pass

    def ejecutar(self, comando: list[str]) -> None:
        self.comandos.append(comando)

    def hacer_ejecutable(self, ruta: Path) -> None:
        pass

    def cambios(self) -> list[tuple[str, Path]]:
        """Crear, cambiar o borrar por archivo, sin contar el fin de línea.

        Van por orden alfabético sin distinguir mayúsculas, igual en todo
        sistema; ordenar `Path` las distingue en Linux y no en Windows.
        """
        lista = []
        for ruta, datos in sorted(self.escrituras.items(), key=lambda par: orden_alfabetico(par[0])):
            if datos is None:
                operacion = "borrar" if ruta.is_file() else None
            elif not ruta.is_file():
                operacion = "crear"
            else:
                operacion = "cambiar" if contenido(ruta) != datos.replace(b"\r\n", b"\n") else None
            if operacion:
                lista.append((operacion, ruta))
        return lista


def orden_alfabetico(ruta: Path) -> tuple[str, str]:
    texto = ruta.as_posix()
    return texto.casefold(), texto


def reemplazar(ruta: Path, llenar: Callable[[Path], object]) -> None:
    """Llena un temporal junto a `ruta` y lo pone en su lugar de una vez.

    Quien lee `ruta` a la vez ve el archivo anterior o el nuevo, nunca uno a
    medias; si algo falla, el anterior queda intacto.
    """
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_name(f".{ruta.name}.{uuid.uuid4().hex}.tmp")
    try:
        llenar(temporal)
        with temporal.open("rb+") as archivo:
            os.fsync(archivo.fileno())
        os.replace(temporal, ruta)
    except BaseException:
        temporal.unlink(missing_ok=True)
        raise


def escribir_atomico(ruta: Path, datos: bytes) -> None:
    """Escribe `datos` en `ruta` con `reemplazar()`, con los permisos que ya tenía."""

    def llenar(temporal: Path) -> None:
        temporal.write_bytes(datos)
        if ruta.exists():
            shutil.copymode(ruta, temporal)

    reemplazar(ruta, llenar)


_actual: Disco = Disco()


def disco() -> Disco:
    return _actual


@contextmanager
def simulado() -> Iterator[DiscoSimulado]:
    global _actual
    anterior, _actual = _actual, DiscoSimulado()
    try:
        yield _actual
    finally:
        _actual = anterior


def leer_texto(ruta: Path) -> str:
    return disco().leer(ruta).decode("utf-8").replace("\r\n", "\n")


def escribir_texto(ruta: Path, texto: str) -> None:
    disco().escribir(ruta, texto.encode("utf-8"))


def archivos(base: Path, rutas: list[str], fuera: AbstractSet[str] = frozenset()) -> set[str]:
    """Rutas relativas de los archivos administrados bajo `base`."""
    actual, encontrados = disco(), set()
    for ruta in rutas:
        objetivo = base / ruta
        candidatos = [objetivo] if actual.es_archivo(objetivo) else actual.debajo(objetivo)
        for archivo in candidatos:
            if actual.es_archivo(archivo) and not IGNORADOS & set(archivo.parts):
                relativa = archivo.relative_to(base).as_posix()
                if relativa not in fuera:
                    encontrados.add(relativa)
    return encontrados


def contenido(archivo: Path) -> bytes:
    """Los bytes del archivo con fin de línea LF, como los guarda git."""
    return disco().leer(archivo).replace(b"\r\n", b"\n")


def mismo_contenido(uno: Path, otro: Path) -> bool:
    return contenido(uno) == contenido(otro)


def diferencias(origen: Path, destino: Path, rutas: list[str], fuera: AbstractSet[str] = frozenset()) -> dict[str, Any]:
    en_origen, en_destino = archivos(origen, rutas, fuera), archivos(destino, rutas, fuera)
    distintos = [r for r in sorted(en_origen & en_destino)
                 if not mismo_contenido(origen / r, destino / r)]
    return {"solo en el origen": sorted(en_origen - en_destino),
            "solo en el destino": sorted(en_destino - en_origen),
            "distintos": distintos}


def espejar(origen: Path, destino: Path, rutas: list[str], fuera: AbstractSet[str] = frozenset()) -> int:
    """Deja `destino` igual a `origen` dentro de las rutas administradas."""
    actual, cambios = disco(), diferencias(origen, destino, rutas, fuera)
    for relativa in cambios["solo en el destino"]:
        actual.borrar(destino / relativa)
    for relativa in cambios["solo en el origen"] + cambios["distintos"]:
        actual.copiar(origen / relativa, destino / relativa)
    for ruta in rutas:
        actual.quitar_vacias(destino / ruta)
    return sum(len(v) for v in cambios.values())
