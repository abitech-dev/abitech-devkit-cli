"""Qué cambia `apply` en un destino, y `apply` mismo.

Los adaptadores leen y escriben por `fs.disco()`. El plan corre el mismo
`apply` sobre el disco simulado, así que anuncia lo que hará sin tocar nada.
"""

import io
import json
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any, NamedTuple

from abitech_devkit import adaptadores, config, fs, git, maquina

# Carpeta del respaldo para lo que `apply` escribe fuera del destino.
FUERA_DEL_DESTINO = "fuera-del-destino"


def instalar_hook_de_commits(configuracion: dict[str, Any], etiqueta: str) -> None:
    """La norma de commits la revisa git, sea cual sea el agente."""
    destino = maquina.expandir(configuracion["proyectos"][etiqueta]["destino"])
    hook = configuracion["global"].get("verificador_de_commits")
    if hook and fs.disco().existe(destino):
        verificador = configuracion["contexto"].ubicar("global", hook) / hook
        if not fs.disco().existe(verificador):
            print(f"{etiqueta}: hook commit-msg omitido; ni el repositorio de configuración ni un pack traen {hook}")
            return
        estado = git.instalar_commit_msg(destino, verificador)
        if estado != "al día":
            print(f"{etiqueta}: hook commit-msg {estado}")


def hook_de_commits_pendiente(configuracion: dict[str, Any], etiqueta: str) -> list[tuple[str, Path]]:
    """Lo que `apply` crearía o cambiaría en el hook de commits del proyecto."""
    configuracion = config.organizacion_de(configuracion, etiqueta)
    with fs.simulado() as disco, redirect_stdout(io.StringIO()):
        instalar_hook_de_commits(configuracion, etiqueta)
    return disco.cambios()


def aplicar(configuracion: dict[str, Any], etiqueta: str) -> None:
    """Escribe en el destino lo de cada agente activo y retira lo de los inactivos."""
    configuracion = config.organizacion_de(configuracion, etiqueta)
    for agente in adaptadores.activos(configuracion, etiqueta):
        adaptadores.modulo(agente).ejecutar("apply", etiqueta, configuracion)
    for agente in adaptadores.inactivos(configuracion, etiqueta):
        retirar = getattr(adaptadores.modulo(agente), "retirar", None)
        if retirar:
            retirar(etiqueta, configuracion)
    if etiqueta != "global":
        instalar_hook_de_commits(configuracion, etiqueta)


class Cambio(NamedTuple):
    operacion: str
    ruta: Path
    # Las claves de primer nivel que cambian, si es un JSON que cambia.
    claves: tuple[str, ...] = ()


def claves_distintas(antes: bytes, despues: bytes) -> tuple[str, ...]:
    """Las claves de primer nivel de dos objetos JSON cuyo valor difiere."""
    try:
        viejo, nuevo = json.loads(antes), json.loads(despues)
    except ValueError:
        return ()
    if not (isinstance(viejo, dict) and isinstance(nuevo, dict)):
        return ()
    return tuple(c for c in dict.fromkeys([*viejo, *nuevo]) if viejo.get(c) != nuevo.get(c))


def calcular(configuracion: dict[str, Any], etiqueta: str) -> list[Cambio]:
    """Cada archivo que `apply` crearía, cambiaría o borraría."""
    # Lo que narran los adaptadores describe escrituras que aquí no ocurren.
    with fs.simulado() as disco, redirect_stdout(io.StringIO()):
        aplicar(configuracion, etiqueta)
    return [Cambio(operacion, ruta, claves_distintas(ruta.read_bytes(), disco.leer(ruta))
                   if operacion == "cambiar" and ruta.suffix == ".json" else ())
            for operacion, ruta in disco.cambios()]


def respaldar(cambios: list[Cambio], destino: Path, carpeta: Path) -> int:
    """Copia a `carpeta` cada archivo que se borra o cambia; devuelve cuántos."""
    pisados = [cambio.ruta for cambio in cambios if cambio.operacion != "crear"]
    for ruta in pisados:
        relativa = ruta.relative_to(destino) if destino in ruta.parents else Path(FUERA_DEL_DESTINO, *ruta.parts[1:])
        fs.disco().copiar(ruta, carpeta / relativa)
    return len(pisados)


def guardados(configuracion: dict[str, Any], etiqueta: str) -> list[tuple[str, Path]]:
    """Cada archivo que `save` crearía, cambiaría o borraría en el repositorio."""
    configuracion = config.organizacion_de(configuracion, etiqueta)
    with fs.simulado() as disco, redirect_stdout(io.StringIO()):
        for agente in adaptadores.activos(configuracion, etiqueta):
            adaptadores.modulo(agente).ejecutar("save", etiqueta, configuracion)
    return disco.cambios()


def destino_de(configuracion: dict[str, Any], etiqueta: str) -> Path:
    entrada = configuracion["global"] if etiqueta == "global" else configuracion["proyectos"][etiqueta]
    return maquina.expandir(entrada["destino"])


def mostrada(ruta: Path, destino: Path) -> str:
    """La ruta relativa al destino si está dentro; si no, completa."""
    return ruta.relative_to(destino).as_posix() if destino in ruta.parents else ruta.as_posix()
