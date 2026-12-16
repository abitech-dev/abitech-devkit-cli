"""Adaptador `agents-md`: `AGENTS.md` y `.agents/` desde la misma fuente que Claude.

Lo leen Codex, Cursor, Copilot, Gemini CLI, opencode, Zed, Amp y otros.
Sin formato común de reglas por ruta, `AGENTS.md` lleva las que valen siempre
y un índice que dice cuál leer antes de tocar cada tipo de archivo. Las skills
van en formato abierto a `.agents/skills/`. El global va a `~/.codex/AGENTS.md`,
porque no hay ruta global común. Un manifiesto registra lo que
instaló el motor: lo ajeno (un `AGENTS.md` del equipo, skills de terceros)
no se toca.
"""

import os
from pathlib import Path
from typing import cast

from abitech_devkit.config import escribir_json, expandir, leer_json
from abitech_devkit.fs import contenido, disco, leer_texto
from abitech_devkit.git import excluir_de_git, incluir_en_git
from abitech_devkit.modelo import Modelo, Regla, de_la_base, del_proyecto

NOMBRE = "agents-md"
API_VERSION = 1
# Las reglas por ruta llegan como índice en `AGENTS.md`.
CAPACIDADES = frozenset({"indice_de_reglas", "skills"})
MARCA = "<!-- Generado por devkit desde la configuración central; no se edita aquí. -->"
MARCAS_ANTERIORES = ("<!-- Generado por sync.py desde abitech-devkit-config; no se edita aquí. -->",)
MANIFIESTO = ".devkit-instalado.json"
EXCLUIDAS_DE_GIT = ["AGENTS.md", ".agents/"]
# Codex deja de leer el AGENTS.md al pasar de 32 KiB (`project_doc_max_bytes`).
TOPE_DE_CODEX = 32 * 1024
AVISO_DEL_INDICE = ("Estas reglas no se cargan solas. Antes de crear o editar un archivo que "
                    "coincida con un patrón, lea la regla que tiene al lado.")


def home_codex() -> Path:
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")


def home_agentes() -> Path:
    return Path.home() / ".agents"


def leer(archivo: Path) -> str:
    return leer_texto(archivo)


def documento(cuerpos: list[str], indexadas: dict[str, Regla]) -> str:
    partes = [MARCA, *[c.strip() for c in cuerpos if c.strip()]]
    if indexadas:
        lineas = []
        for mostrada, regla in sorted(indexadas.items()):
            cuando = ", ".join(f"`{r}`" for r in regla.rutas) or "cualquier tarea"
            lineas.append(f"- {cuando} → `{mostrada}`")
        partes.append(f"## Reglas por tipo de archivo\n\n{AVISO_DEL_INDICE}\n\n" + "\n".join(lineas))
    return "\n\n".join(partes) + "\n"


def archivos_de_skills(modelo: Modelo, carpeta: Path) -> dict[Path, Path | str]:
    return {carpeta / skill.nombre / relativa: origen
            for skill in modelo.skills for relativa, origen in skill.archivos.items()}


def plan_global(configuracion: dict) -> dict[Path, Path | str]:
    """Cada archivo de `~/.codex` y `~/.agents` con su origen o su texto.

    Las reglas sin `paths` van dentro de `AGENTS.md`; las demás, al índice.
    """
    agentes, modelo = home_agentes(), de_la_base(configuracion)
    plan, indexadas, siempre = archivos_de_skills(modelo, agentes / "skills"), {}, []
    for regla in modelo.reglas:
        if regla.rutas:
            destino = agentes / "rules" / regla.clave
            indexadas[destino.as_posix()] = regla
            plan[destino] = regla.origen
        else:
            siempre.append(regla.cuerpo)
    plan[home_codex() / "AGENTS.md"] = documento(siempre, indexadas)
    return plan


def plan_proyecto(configuracion: dict, etiqueta: str) -> dict[Path, Path | str]:
    """Cada archivo de `AGENTS.md` y `.agents/` del proyecto con su origen o su texto.

    Todas sus reglas van al índice; `AGENTS.md` lleva su `CLAUDE.md`.
    """
    destino = expandir(configuracion["projects"][etiqueta]["destino"])
    modelo = del_proyecto(configuracion, etiqueta)
    indexadas = {f".agents/rules/{regla.clave}": regla for regla in modelo.reglas}
    plan = archivos_de_skills(modelo, destino / ".agents" / "skills")
    plan.update({destino / mostrada: regla.origen for mostrada, regla in indexadas.items()})
    plan[destino / "AGENTS.md"] = documento([modelo.instrucciones], indexadas)
    return plan


def agents_md_global(configuracion: dict) -> str:
    return cast(str, plan_global(configuracion)[home_codex() / "AGENTS.md"])


def agents_md_proyecto(configuracion: dict, etiqueta: str) -> str:
    destino = expandir(configuracion["projects"][etiqueta]["destino"])
    return cast(str, plan_proyecto(configuracion, etiqueta)[destino / "AGENTS.md"])


def validar(configuracion: dict, etiqueta: str) -> bool:
    """El `AGENTS.md` del proyecto cabe entero en lo que Codex lee."""
    tamano = len(agents_md_proyecto(configuracion, etiqueta).encode("utf-8"))
    if tamano <= TOPE_DE_CODEX:
        return False
    print(f"  ERROR  AGENTS.md pesa {tamano} bytes y Codex lee hasta {TOPE_DE_CODEX}; recorte CLAUDE.md o las reglas.")
    return True


def deseado(origen: Path | str) -> bytes:
    return origen.encode("utf-8") if isinstance(origen, str) else contenido(origen)


def es_ajeno(destino: Path, instalados: set[str]) -> bool:
    """Un `AGENTS.md` que no generó el motor es del equipo."""
    return (destino.name == "AGENTS.md" and disco().existe(destino) and destino.as_posix() not in instalados
            and not any(marca in leer(destino) for marca in (MARCA, *MARCAS_ANTERIORES)))


def borrar(archivo: Path, tope: Path) -> int:
    """Borra el archivo y las carpetas que quedan vacías, sin pasar de `tope`."""
    if not disco().existe(archivo):
        return 0
    disco().borrar(archivo)
    for carpeta in archivo.parents:
        if carpeta == tope or tope not in carpeta.parents or disco().hijos(carpeta):
            break
        disco().quitar_carpeta(carpeta)
    return 1


def comparar(plan: dict[Path, Path | str], registro: Path) -> list[str]:
    instalados = set(leer_json(registro).get("archivos", []))
    lineas = [f"desactualizado: {destino}" for destino, origen in sorted(plan.items())
              if not es_ajeno(destino, instalados)
              and (not disco().existe(destino) or contenido(destino) != deseado(origen))]
    sobrantes = sorted(s for s in instalados - {d.as_posix() for d in plan} if disco().existe(Path(s)))
    return lineas + [f"sobra: {s}" for s in sobrantes]


def aplicar(plan: dict[Path, Path | str], registro: Path, tope: Path) -> tuple[int, list[str]]:
    instalados = set(leer_json(registro).get("archivos", []))
    escritos, omitidos, cambios = [], [], 0
    for destino, origen in sorted(plan.items()):
        if es_ajeno(destino, instalados):
            omitidos.append(destino.name)
            continue
        if not disco().existe(destino) or contenido(destino) != deseado(origen):
            disco().escribir(destino, deseado(origen))
            cambios += 1
        escritos.append(destino.as_posix())
    cambios += sum(borrar(Path(s), tope) for s in instalados - set(escritos))
    escribir_json(registro, {"archivos": sorted(escritos)})
    return cambios, omitidos


def ubicacion(configuracion: dict, etiqueta: str) -> tuple[Path, Path]:
    """El manifiesto del destino y la carpeta de la que no se borra nada."""
    if etiqueta == "global":
        return home_agentes() / MANIFIESTO, home_agentes().parent
    destino = expandir(configuracion["projects"][etiqueta]["destino"])
    return destino / ".agents" / MANIFIESTO, destino


def ejecutar(accion: str, etiqueta: str, configuracion: dict) -> bool:
    """Devuelve True si `estado` halló diferencias; `guardar` no aplica."""
    registro, tope = ubicacion(configuracion, etiqueta)
    if not disco().existe(tope):
        print(f"{etiqueta} (agents-md): el destino {tope} no existe; se omite.")
        return False
    plan = plan_global(configuracion) if etiqueta == "global" else plan_proyecto(configuracion, etiqueta)
    if accion == "estado":
        lineas = comparar(plan, registro)
        print(f"{etiqueta} (agents-md): {'sin diferencias' if not lineas else f'{len(lineas)} diferencias'}")
        for linea in lineas:
            print(f"  {linea}")
        return bool(lineas)
    if accion == "guardar":
        return False
    cambios, omitidos = aplicar(plan, registro, tope)
    extra = [f"omitido por ser del proyecto: {', '.join(omitidos)}"] if omitidos else []
    if etiqueta != "global" and configuracion["projects"][etiqueta]["modo"] == "privado":
        nuevas = excluir_de_git(tope, EXCLUIDAS_DE_GIT)
        extra += [f"excluido de git: {', '.join(nuevas)}"] if nuevas else []
    elif etiqueta != "global":
        versionadas = incluir_en_git(tope, EXCLUIDAS_DE_GIT)
        extra += [f"vuelve a git: {', '.join(versionadas)}"] if versionadas else []
    print(f"{etiqueta} (agents-md): {cambios} archivos generados" + (f"; {'; '.join(extra)}" if extra else ""))
    return False


def retirar(etiqueta: str, configuracion: dict) -> None:
    """Quita lo que generó el motor cuando el destino deja de usar `AGENTS.md`."""
    registro, tope = ubicacion(configuracion, etiqueta)
    if not disco().existe(registro):
        return
    quitados = sum(borrar(Path(s), tope) for s in leer_json(registro).get("archivos", []))
    borrar(registro, tope)
    print(f"{etiqueta} (agents-md): {quitados} archivos retirados")
