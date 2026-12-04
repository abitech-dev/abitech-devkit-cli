"""Adaptador de Codex: `AGENTS.md` y `.agents/` desde la misma fuente que Claude.

Codex no carga reglas por ruta. `AGENTS.md` lleva las reglas que valen siempre
y un índice que dice cuál leer antes de tocar cada tipo de archivo. Las skills
van en formato abierto a `.agents/skills/`. Un manifiesto registra lo que
instaló el motor: lo ajeno (un `AGENTS.md` del equipo, skills de terceros)
no se toca.
"""

import os
from pathlib import Path

from abitech_devkit import config
from abitech_devkit.biblioteca import de_la_pieza, indice, piezas_de
from abitech_devkit.config import escribir_json, expandir, leer_json
from abitech_devkit.fs import IGNORADOS, contenido, disco, leer_texto
from abitech_devkit.git import excluir_de_git

NOMBRE = "codex"
API_VERSION = 1
# Las reglas por ruta llegan como índice en `AGENTS.md`.
CAPACIDADES = frozenset({"indice_de_reglas", "skills"})
MARCA = "<!-- Generado por devkit desde la configuración central; no se edita aquí. -->"
MARCAS_ANTERIORES = ("<!-- Generado por sync.py desde abitech-devkit-config; no se edita aquí. -->",)
MANIFIESTO = ".devkit-instalado.json"
EXCLUIDAS_DE_GIT = ["AGENTS.md", ".agents/"]
AVISO_DEL_INDICE = ("Codex no carga estas reglas por su cuenta. Antes de crear o editar un archivo que "
                    "coincida con un patrón, lea la regla que tiene al lado.")


def home_codex() -> Path:
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")


def home_agentes() -> Path:
    return Path.home() / ".agents"


def leer(archivo: Path) -> str:
    return leer_texto(archivo)


def partir(texto: str) -> tuple[list[str], str]:
    """Los `paths` del frontmatter y el cuerpo sin él."""
    if not texto.startswith("---\n"):
        return [], texto
    _, cabecera, cuerpo = texto.split("---\n", 2)
    rutas = [l.strip()[2:].strip().strip("\"'") for l in cabecera.splitlines() if l.strip().startswith("- ")]
    return rutas, cuerpo.lstrip("\n")


def documento(cuerpos: list[str], reglas: dict[str, Path]) -> str:
    partes = [MARCA, *[c.strip() for c in cuerpos if c.strip()]]
    if reglas:
        lineas = []
        for mostrada, archivo in sorted(reglas.items()):
            rutas = partir(leer(archivo))[0]
            cuando = ", ".join(f"`{r}`" for r in rutas) or "cualquier tarea"
            lineas.append(f"- {cuando} → `{mostrada}`")
        partes.append(f"## Reglas por tipo de archivo\n\n{AVISO_DEL_INDICE}\n\n" + "\n".join(lineas))
    return "\n\n".join(partes) + "\n"


def de_la_carpeta(carpeta: Path) -> list[Path]:
    return sorted(a for a in disco().debajo(carpeta) if disco().es_archivo(a) and not IGNORADOS & set(a.parts))


def plan_global(configuracion: dict) -> dict[Path, Path | str]:
    """Cada archivo de `~/.codex` y `~/.agents` con su origen o su texto."""
    agentes, siempre, reglas, plan = home_agentes(), [], {}, {}
    for ruta in configuracion["global"]["rutas"]:
        for archivo in de_la_carpeta(config.GLOBAL / ruta):
            relativa = archivo.relative_to(config.GLOBAL)
            if ruta.startswith("skills/"):
                plan[agentes / relativa] = archivo
            elif ruta.startswith("rules/") and archivo.suffix == ".md":
                if partir(leer(archivo))[0]:
                    reglas[(agentes / relativa).as_posix()] = archivo
                    plan[agentes / relativa] = archivo
                else:
                    siempre.append(partir(leer(archivo))[1])
    plan[home_codex() / "AGENTS.md"] = documento(siempre, reglas)
    return plan


def plan_proyecto(configuracion: dict, etiqueta: str) -> dict[Path, Path | str]:
    """Cada archivo de `AGENTS.md` y `.agents/` del proyecto con su origen o su texto."""
    destino = expandir(configuracion["projects"][etiqueta]["destino"])
    guardado = config.carpeta_del_proyecto(configuracion, etiqueta)
    reglas, plan = {}, {}
    for clave, archivo in de_la_pieza(indice(), piezas_de(configuracion, etiqueta)).items():
        if clave.startswith("skills/"):
            plan[destino / ".agents" / clave] = archivo
        else:
            reglas[f".agents/rules/{clave}"] = archivo
    propias = guardado / ".claude" / "rules"
    for archivo in de_la_carpeta(propias):
        if archivo.suffix == ".md":
            reglas[f".agents/rules/{archivo.relative_to(propias).as_posix()}"] = archivo
    skills = guardado / ".claude" / "skills"
    for archivo in de_la_carpeta(skills):
        plan[destino / ".agents" / "skills" / archivo.relative_to(skills)] = archivo
    plan.update({destino / relativa: archivo for relativa, archivo in reglas.items()})
    claude_md = guardado / "CLAUDE.md"
    plan[destino / "AGENTS.md"] = documento([leer(claude_md)] if disco().existe(claude_md) else [], reglas)
    return plan


def agents_md_global(configuracion: dict) -> str:
    return plan_global(configuracion)[home_codex() / "AGENTS.md"]


def agents_md_proyecto(configuracion: dict, etiqueta: str) -> str:
    destino = expandir(configuracion["projects"][etiqueta]["destino"])
    return plan_proyecto(configuracion, etiqueta)[destino / "AGENTS.md"]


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
        print(f"{etiqueta} (codex): el destino {tope} no existe; se omite.")
        return False
    plan = plan_global(configuracion) if etiqueta == "global" else plan_proyecto(configuracion, etiqueta)
    if accion == "estado":
        lineas = comparar(plan, registro)
        print(f"{etiqueta} (codex): {'sin diferencias' if not lineas else f'{len(lineas)} diferencias'}")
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
    print(f"{etiqueta} (codex): {cambios} archivos generados" + (f"; {'; '.join(extra)}" if extra else ""))
    return False


def retirar(etiqueta: str, configuracion: dict) -> None:
    """Quita lo que generó el motor cuando el destino deja de usar Codex."""
    registro, tope = ubicacion(configuracion, etiqueta)
    if not disco().existe(registro):
        return
    quitados = sum(borrar(Path(s), tope) for s in leer_json(registro).get("archivos", []))
    borrar(registro, tope)
    print(f"{etiqueta} (codex): {quitados} archivos retirados")
