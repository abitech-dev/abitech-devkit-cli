"""Qué reglas de la biblioteca corresponden a un proyecto, por sus archivos.

Cada regla declara en `catalog.json` sus señales (`detectar`). Basta una
señal para detectarla, y una señal exige todo lo que nombra.
"""

import json
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from abitech_devkit import biblioteca, config
from abitech_devkit.fs import disco, leer_texto

# Las secciones de dependencias de composer.json y package.json.
SECCIONES_JSON = ("require", "require-dev", "dependencies", "devDependencies", "peerDependencies")


@dataclass(frozen=True)
class Propuesta:
    perfil: str | None
    mas: list[str]


def normalizado(nombre: str) -> str:
    """El nombre de un paquete como lo compara PyPI (PEP 503)."""
    return re.sub(r"[-_.]+", "-", nombre).lower()


def dependencias(manifiesto: Path) -> set[str]:
    """Los paquetes que declara un `composer.json`, un `package.json` o un `pyproject.toml`."""
    try:
        if manifiesto.suffix == ".json":
            datos = json.loads(leer_texto(manifiesto))
            return {normalizado(n) for s in SECCIONES_JSON for n in datos.get(s, {})}
        if manifiesto.suffix == ".toml":
            return dependencias_de_pyproject(tomllib.loads(leer_texto(manifiesto)))
    except (ValueError, AttributeError):
        return set()
    return set()


def dependencias_de_pyproject(datos: dict[str, Any]) -> set[str]:
    proyecto = datos.get("project", {})
    requisitos = [*proyecto.get("dependencies", [])]
    for grupo in [*proyecto.get("optional-dependencies", {}).values(), *datos.get("dependency-groups", {}).values()]:
        requisitos += [r for r in grupo if isinstance(r, str)]
    nombres = {m.group(0) for r in requisitos if (m := re.match(r"[A-Za-z0-9][A-Za-z0-9._-]*", r))}
    nombres |= set(datos.get("tool", {}).get("poetry", {}).get("dependencies", {}))
    return {normalizado(n) for n in nombres}


def cumple(carpeta: Path, senal: dict[str, str]) -> bool:
    """Algún archivo del patrón tiene la dependencia y el texto que pide la señal."""
    for archivo in sorted(carpeta.glob(senal["archivo"])):
        if not disco().es_archivo(archivo):
            continue
        if "dependencia" in senal and normalizado(senal["dependencia"]) not in dependencias(archivo):
            continue
        if "contiene" in senal and senal["contiene"] not in leer_texto(archivo):
            continue
        return True
    return False


def reglas_detectadas(contexto: config.Contexto, carpeta: Path) -> list[str]:
    """Las reglas cuyas señales cumple la carpeta, por nombre."""
    return sorted(clave.removeprefix("tech/") for clave, entrada in biblioteca.catalogo(contexto).items()
                  if clave.startswith("tech/") and isinstance(entrada, dict)
                  and any(cumple(carpeta, senal) for senal in entrada.get("detectar", [])))


def propuesta(contexto: config.Contexto, detectadas: list[str]) -> Propuesta:
    """El perfil que cubre más reglas detectadas sin traer una detectable ausente.
    Lo que el perfil no cubre va a `mas`, con las reglas que el catálogo exige."""
    catalogo = biblioteca.catalogo(contexto)
    detectables = {c.removeprefix("tech/") for c, e in catalogo.items() if isinstance(e, dict) and e.get("detectar")}
    candidatos = []
    for nombre in biblioteca.perfiles(contexto):
        reglas = biblioteca.leer_perfil(contexto, nombre)["reglas"]
        cubiertas = reglas & set(detectadas)
        if cubiertas and not (reglas & detectables) - set(detectadas):
            candidatos.append((-len(cubiertas), len(reglas), nombre, reglas))
    perfil, del_perfil = min(candidatos)[2:] if candidatos else (None, set())
    elegidas = {f"tech/{regla}" for regla in del_perfil | set(detectadas)}
    exigidas = {r.removeprefix("tech/") for r in biblioteca.requisitos_faltantes(catalogo, elegidas)
                if r.startswith("tech/")}
    return Propuesta(perfil, sorted(set(detectadas) - del_perfil | exigidas))
