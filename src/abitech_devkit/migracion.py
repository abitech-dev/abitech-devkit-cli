"""`devkit migrate`: pasa `devkit.json` y los `devkit.lock.json` a TOML.

Cada repositorio de configuración (el central y cada organización) queda con
un `devkit.toml` y un `devkit.lock`. Escribe por `fs.disco()`, así que la CLI
muestra antes lo que hará.
"""

from pathlib import Path

from abitech_devkit import config
from abitech_devkit.biblioteca import BLOQUEO, BLOQUEO_ANTERIOR, CABECERA_DEL_BLOQUEO
from abitech_devkit.config import CONFIGURACION, CONFIGURACION_ANTERIOR, escribir_toml, leer_json
from abitech_devkit.fs import disco

CABECERA = ("# Qué lleva cada destino: la base global, las organizaciones y cada proyecto.\n"
            "# Las rutas de esta máquina van en ~/.config/devkit/machine.toml.")
ORDEN = ("global", "organizaciones", "projects")


def migrar_repositorio(repositorio: Path) -> None:
    """Escribe `devkit.toml` y `devkit.lock` y borra el formato anterior."""
    anterior = repositorio / CONFIGURACION_ANTERIOR
    if not disco().existe(anterior):
        return
    datos = leer_json(anterior)
    datos.pop("$schema", None)
    ordenados = {clave: datos.pop(clave) for clave in ORDEN if clave in datos} | datos
    ordenados["proyectos"] = ordenados.pop("projects", {})
    escribir_toml(repositorio / CONFIGURACION, ordenados, CABECERA)
    bloqueos = {}
    for archivo in disco().debajo(repositorio / "projects"):
        if archivo.name == BLOQUEO_ANTERIOR and archivo.parent.parent == repositorio / "projects":
            bloqueos[archivo.parent.name] = leer_json(archivo)
            disco().borrar(archivo)
    if bloqueos:
        escribir_toml(repositorio / BLOQUEO, {"version": 1, "proyectos": dict(sorted(bloqueos.items()))},
                      CABECERA_DEL_BLOQUEO)
    disco().borrar(anterior)


def migrar(central: Path, configuracion: dict, maquina: dict | None = None) -> None:
    """Migra el central y cada organización que esté en esta máquina."""
    for repositorio in (central, *config.organizaciones(central, configuracion, maquina or {}).values()):
        migrar_repositorio(repositorio)
