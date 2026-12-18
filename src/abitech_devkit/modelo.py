"""El modelo neutro: lo que lleva un destino, sin la forma de ningún agente.

Cada adaptador lo traduce a sus archivos. Lleva reglas y skills; los hooks y
los subagentes siguen siendo propios del adaptador `claude`.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from abitech_devkit import config
from abitech_devkit.biblioteca import de_la_pieza, indice, piezas_de
from abitech_devkit.errores import DevkitError
from abitech_devkit.fs import IGNORADOS, disco, leer_texto


@dataclass(frozen=True)
class Regla:
    """Una regla con su clave bajo `rules/`; sin `rutas` vale en cualquier tarea."""

    clave: str
    origen: Path
    rutas: tuple[str, ...]
    cuerpo: str

    @classmethod
    def leer(cls, clave: str, origen: Path) -> "Regla":
        rutas, cuerpo = partir(leer_texto(origen), origen)
        return cls(clave, origen, tuple(rutas), cuerpo)


@dataclass(frozen=True)
class Skill:
    """Una skill con cada archivo por su ruta dentro de la carpeta de la skill."""

    nombre: str
    archivos: dict[str, Path]


@dataclass(frozen=True)
class Modelo:
    """Las instrucciones que valen siempre (el `CLAUDE.md` del proyecto), reglas y skills."""

    instrucciones: str
    reglas: list[Regla]
    skills: list[Skill]


def partir(texto: str, origen: Path) -> tuple[list[str], str]:
    """Los `paths` del frontmatter y el cuerpo sin él."""
    if not texto.startswith("---\n"):
        return [], texto
    partes = texto.split("---\n", 2)
    # El cierre puede ser la última línea del archivo, sin salto.
    if len(partes) == 2 and f"\n{partes[1]}".endswith("\n---"):
        partes = ["", partes[1].removesuffix("---"), ""]
    if len(partes) < 3:
        raise DevkitError(f"{origen}: el frontmatter abre con --- y no cierra. "
                          "Añada una línea --- al final de la cabecera.")
    _, cabecera, cuerpo = partes
    rutas = [linea.strip()[2:].strip().strip("\"'") for linea in cabecera.splitlines() if linea.strip().startswith("- ")]
    return rutas, cuerpo.lstrip("\n")


def de_la_carpeta(carpeta: Path) -> list[Path]:
    return sorted(a for a in disco().debajo(carpeta) if disco().es_archivo(a) and not IGNORADOS & set(a.parts))


def skills_de(archivos: dict[str, Path]) -> list[Skill]:
    """Agrupa `<nombre>/<ruta>` en una skill por nombre, en el orden en que aparecen."""
    agrupados: dict[str, dict[str, Path]] = {}
    for relativa, origen in archivos.items():
        nombre, _, resto = relativa.partition("/")
        agrupados.setdefault(nombre, {})[resto] = origen
    return [Skill(nombre, suyos) for nombre, suyos in agrupados.items()]


def de_la_base(configuracion: dict[str, Any]) -> Modelo:
    """Las reglas y skills de `global` que lista `rutas`."""
    reglas, skills = [], {}
    for ruta in configuracion["global"]["rutas"]:
        for relativa, capa in sorted(configuracion["contexto"].repartir("global", ruta).items()):
            archivo = capa / relativa
            if relativa.startswith("skills/"):
                skills[relativa.removeprefix("skills/")] = archivo
            elif relativa.startswith("rules/") and archivo.suffix == ".md":
                reglas.append(Regla.leer(relativa.removeprefix("rules/"), archivo))
    return Modelo("", reglas, skills_de(skills))


def del_proyecto(configuracion: dict[str, Any], etiqueta: str) -> Modelo:
    """Lo que el proyecto eligió de la biblioteca más sus reglas, skills y `CLAUDE.md`."""
    guardado = config.carpeta_del_proyecto(configuracion, etiqueta)
    reglas, skills = [], {}
    for clave, archivo in de_la_pieza(indice(configuracion["contexto"]), piezas_de(configuracion, etiqueta)).items():
        if clave.startswith("skills/"):
            skills[clave.removeprefix("skills/")] = archivo
        else:
            reglas.append(Regla.leer(clave, archivo))
    propias = guardado / ".claude" / "rules"
    reglas += [Regla.leer(a.relative_to(propias).as_posix(), a) for a in de_la_carpeta(propias) if a.suffix == ".md"]
    suyas = guardado / ".claude" / "skills"
    skills.update({a.relative_to(suyas).as_posix(): a for a in de_la_carpeta(suyas)})
    claude_md = guardado / "CLAUDE.md"
    return Modelo(leer_texto(claude_md) if disco().existe(claude_md) else "", reglas, skills_de(skills))
