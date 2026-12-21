"""Alta de un proyecto en el repositorio de configuración y en esta máquina."""

import json
import re
from pathlib import Path
from typing import Any

from abitech_devkit import biblioteca, config, inicio, maquina
from abitech_devkit.errores import DevkitError
from abitech_devkit.fs import disco, escribir_texto, leer_texto

PLANTILLA = Path("projects/_plantilla/CLAUDE.md")
# Lo que un proyecto trae de Claude Code antes de sumarse a devkit.
CONFIGURACION_PROPIA = ("CLAUDE.md", ".claude")
CABECERA = re.compile(r"^[ \t]*\[\[?[ \t]*(?P<clave>[^\]]+?)[ \t]*\]\]?[ \t]*(?:#.*)?$", re.MULTILINE)


def exigir_nombre_valido(nombre: str) -> None:
    if rechazo := biblioteca.rechazo_del_nombre(nombre):
        raise DevkitError(f"No se puede declarar «{nombre}»: {rechazo}. Elija otro con --nombre.")


def exigir_piezas(contexto: config.Contexto, perfil: str | None, mas: list[str]) -> None:
    """El perfil y cada pieza de `mas` existen en alguna capa."""
    if perfil and perfil not in biblioteca.perfiles(contexto):
        raise DevkitError(f"El perfil «{perfil}» no existe en profiles/.")
    mapa, servidores = biblioteca.indice(contexto), biblioteca.servidores(contexto)
    for pieza in mas:
        if not biblioteca.es_regla(pieza, mapa) and not biblioteca.es_skill(pieza, mapa) and pieza not in servidores:
            raise DevkitError(f"«{pieza}» no es una regla, una skill ni un servidor MCP de la biblioteca.")


def exigir_entrada_aceptada(configuracion: dict[str, Any], nombre: str, entrada: dict[str, Any]) -> None:
    """Se detiene si `check` rechazaría la entrada del proyecto, como una
    regla sin lo que requiere."""
    con_ella = {**configuracion, "proyectos": {**configuracion["proyectos"], nombre: entrada}}
    errores = biblioteca.errores_del_proyecto(con_ella, nombre)
    if not errores:
        return
    elegidos = {pieza.removesuffix(".md") for pieza in biblioteca.piezas_de(con_ella, nombre)}
    faltan = [r.removeprefix("tech/") for r in biblioteca.requisitos_faltantes(
        biblioteca.catalogo(configuracion["contexto"]), elegidos) if r.startswith("tech/")]
    perfil = "".join(f"--perfil {p} " for p in entrada.get("extends", []))
    salida = (f"Repita con {perfil}--mas {' '.join([*entrada.get('mas', []), *faltan])}." if faltan
              else "Corrija la elección.")
    raise DevkitError(f"check rechazaría {nombre}:\n" + "".join(f"  {error}\n" for error in errores)
                      + f"{salida} Nada se escribió.")


def bloque(nombre: str, entrada: dict[str, Any]) -> str:
    """La tabla del proyecto en TOML, con las claves en el orden de la referencia."""
    lineas = [f"[proyectos.{maquina.clave_toml(nombre)}]"]
    lineas += [f"{c} = {json.dumps(entrada[c], ensure_ascii=False)}" for c in ("modo", "extends", "mas") if c in entrada]
    return "\n".join(lineas) + "\n"


def tabla_del_proyecto(texto: str, nombre: str) -> tuple[int, int] | None:
    """Dónde está la tabla del proyecto en `devkit.toml`, con sus subtablas.
    Los blancos y comentarios del final son de la tabla que sigue."""
    claves = {f"proyectos.{nombre}", f"proyectos.{json.dumps(nombre, ensure_ascii=False)}"}
    cabeceras = list(CABECERA.finditer(texto))
    for orden, cabecera in enumerate(cabeceras):
        if cabecera["clave"] not in claves:
            continue
        siguiente = next((otra.start() for otra in cabeceras[orden + 1:]
                          if not any(otra["clave"].startswith(clave + ".") for clave in claves)), len(texto))
        lineas = texto[cabecera.start():siguiente].split("\n")
        while lineas and (not lineas[-1].strip() or lineas[-1].lstrip().startswith("#")):
            lineas.pop()
        return cabecera.start(), cabecera.start() + len("\n".join(lineas))
    return None


def declarar(central: Path, nombre: str, entrada: dict[str, Any]) -> None:
    """Agrega el proyecto al final de `devkit.toml`, sin tocar lo demás."""
    archivo = central / config.CONFIGURACION
    texto = leer_texto(archivo)
    escribir_texto(archivo, texto.rstrip("\n") + "\n\n" + bloque(nombre, entrada))


def copiar_plantilla(central: Path, nombre: str) -> Path | None:
    """El `CLAUDE.md` de partida, si el proyecto no lo tiene. Sale de la
    plantilla del repositorio o, si no la trae, de la de `init`.
    Devuelve la plantilla usada."""
    destino = central / "projects" / nombre / "CLAUDE.md"
    if disco().existe(destino):
        return None
    origen = central / PLANTILLA
    if not disco().existe(origen):
        origen = inicio.PLANTILLA / "comun" / PLANTILLA
    escribir_texto(destino, leer_texto(origen))
    return origen


def tiene_configuracion(carpeta: Path) -> bool:
    return any(disco().existe(carpeta / ruta) for ruta in CONFIGURACION_PROPIA)


def exigir_destino_libre(nombre: str, carpeta: Path) -> bool:
    """Si la máquina ya anota otra carpeta para ese nombre, se detiene.
    Devuelve si falta anotarla."""
    anotada = maquina.leer().get("destinos", {}).get(nombre)
    if anotada is None:
        return True
    if maquina.expandir(anotada) != carpeta:
        raise DevkitError(f"Esta máquina ya anota {nombre} en {anotada}. Si el proyecto se mudó, "
                          f"cambie esa ruta en {maquina.ruta()}.")
    return False
