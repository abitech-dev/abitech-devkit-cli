"""Rutas del repositorio central y de los packs, y lectura de `devkit.toml`.

El motor no vive dentro del repositorio central: la CLI lo ubica y llama a
`fijar_raiz()` antes de leer nada. Cada carpeta de contenido (`global`,
`library`, `profiles`, `agents`) se busca primero en el central y luego en
los packs de `paquetes`, en su orden. `global` se busca además en cada
organización, entre el central y los packs.
"""

import json
import os
import re
import sys
import tomllib
from pathlib import Path

from abitech_devkit import maquina as maquina_local
from abitech_devkit import paquetes
from abitech_devkit.errores import DevkitError
from abitech_devkit.fs import disco, escribir_texto, leer_texto

RAIZ = GLOBAL = BIBLIOTECA = PERFILES = AGENTES = Path()
PAQUETES: list[Path] = []
ORGANIZACIONES: list[Path] = []
LISTAS_DE_LA_BASE = ("rutas", "rutas_personales", "plugins_personales")
# Las pone `cargar`; no vienen de `devkit.toml`.
CALCULADAS = ("projects", "carpetas", "sin_destino")
# Lo que pesan las reglas al tocar una muestra; pasarlo es error (core/08).
TOPE_DE_TOKENS = 20_000
CONFIGURACION, CONFIGURACION_ANTERIOR = "devkit.toml", "devkit.json"
CLAVE_SIMPLE = re.compile(r"^[A-Za-z0-9_-]+$")
# Una lista más larga que esto va un elemento por línea.
ANCHO_DE_LISTA = 60


def fijar_raiz(raiz: Path) -> None:
    global RAIZ, GLOBAL, BIBLIOTECA, PERFILES, AGENTES, PAQUETES, ORGANIZACIONES
    RAIZ, PAQUETES, ORGANIZACIONES = raiz.resolve(), [], []
    GLOBAL = RAIZ / "global"
    BIBLIOTECA = RAIZ / "library"
    PERFILES = RAIZ / "profiles"
    # Lo propio de cada agente (ajustes, subagentes), una carpeta por agente.
    AGENTES = RAIZ / "agents"


fijar_raiz(Path.cwd())


def capas(carpeta: str) -> list[Path]:
    """La carpeta de contenido del central y la de cada pack, de mayor a menor prioridad."""
    propia = {"global": GLOBAL, "library": BIBLIOTECA, "profiles": PERFILES, "agents": AGENTES}[carpeta]
    de_organizaciones = [raiz / "global" for raiz in ORGANIZACIONES] if carpeta == "global" else []
    return [propia, *de_organizaciones, *(paquete / carpeta for paquete in PAQUETES)]


def ubicar(carpeta: str, relativa: str) -> Path:
    """La primera capa que tiene `relativa`; si ninguna, la del central."""
    todas = capas(carpeta)
    return next((capa for capa in todas if disco().existe(capa / relativa)), todas[0])


def es_migrado(repositorio: Path) -> bool:
    return disco().existe(repositorio / CONFIGURACION)


def leer_repositorio(repositorio: Path) -> dict | None:
    """`devkit.toml` del repositorio, o su `devkit.json` si aún no migró."""
    if es_migrado(repositorio):
        datos = leer_toml(repositorio / CONFIGURACION)
        datos["projects"] = datos.pop("proyectos", {})
        return datos
    if not disco().existe(repositorio / CONFIGURACION_ANTERIOR):
        return None
    print(f"{repositorio / CONFIGURACION_ANTERIOR}: formato anterior; pásela a TOML con `devkit migrate`.",
          file=sys.stderr)
    datos = leer_json(repositorio / CONFIGURACION_ANTERIOR)
    datos.pop("$schema", None)
    datos.setdefault("projects", {})
    return datos


def cargar(maquina: dict | None = None) -> dict:
    """La configuración con los proyectos de cada organización y las rutas de esta máquina."""
    maquina = maquina or {}
    global PAQUETES, ORGANIZACIONES
    configuracion = leer_repositorio(RAIZ)
    if configuracion is None:
        raise DevkitError(f"{RAIZ} no tiene {CONFIGURACION}.")
    PAQUETES, ORGANIZACIONES = paquetes.raices(configuracion.get("paquetes", [])), []
    carpetas = {etiqueta: RAIZ / "projects" / etiqueta for etiqueta in configuracion["projects"]}
    for nombre, raiz in organizaciones(configuracion, maquina).items():
        datos = leer_repositorio(raiz)
        if datos is None:
            print(f"organización {nombre}: no está en {raiz}; se omite.")
            continue
        ORGANIZACIONES.append(raiz)
        sumar_base(configuracion["global"], datos.get("global", {}))
        for etiqueta, entrada in datos["projects"].items():
            if etiqueta in configuracion["projects"]:
                raise DevkitError(f"Proyecto repetido: {etiqueta} (organización {nombre})")
            configuracion["projects"][etiqueta] = entrada
            carpetas[etiqueta] = raiz / "projects" / etiqueta
    configuracion["carpetas"] = carpetas
    configuracion["sin_destino"] = maquina_local.aplicar(configuracion, maquina)
    return configuracion


def sumar_base(propia: dict, de_la_organizacion: dict) -> None:
    """Lo que la base de una organización suma a la del central; así el central
    no nombra una pieza que solo trae una organización."""
    for clave in LISTAS_DE_LA_BASE:
        suma = propia.get(clave, []) + de_la_organizacion.get(clave, [])
        if suma:
            propia[clave] = list(dict.fromkeys(suma))


def organizaciones(configuracion: dict, maquina: dict) -> dict[str, Path]:
    """La carpeta de cada organización; la de `machine.toml` pisa la declarada."""
    rutas = {**configuracion.get("organizaciones", {}), **maquina.get("organizaciones", {})}
    return {nombre: (RAIZ / ruta).resolve() for nombre, ruta in rutas.items()}


def carpeta_del_proyecto(configuracion: dict, etiqueta: str) -> Path:
    """Dónde se guarda el proyecto: el repositorio de su organización."""
    return configuracion.get("carpetas", {}).get(etiqueta, RAIZ / "projects" / etiqueta)


def expandir(ruta: str) -> Path:
    return Path(os.path.expanduser(ruta)).resolve()


def leer_json(ruta: Path) -> dict:
    return json.loads(leer_texto(ruta)) if disco().existe(ruta) else {}


def escribir_json(ruta: Path, datos: dict) -> None:
    escribir_texto(ruta, json.dumps(datos, indent=2, ensure_ascii=False) + "\n")


def leer_toml(ruta: Path) -> dict:
    return tomllib.loads(leer_texto(ruta)) if disco().existe(ruta) else {}


def clave_toml(clave: str) -> str:
    return clave if CLAVE_SIMPLE.match(clave) else json.dumps(clave, ensure_ascii=False)


def valor_toml(valor: object) -> str:
    # Las secuencias de escape de JSON valen también en una cadena básica de TOML.
    if isinstance(valor, bool):
        return "true" if valor else "false"
    if isinstance(valor, (int, str)):
        return json.dumps(valor, ensure_ascii=False)
    if isinstance(valor, list):
        elementos = [valor_toml(v) for v in valor]
        corta = "[" + ", ".join(elementos) + "]"
        if len(corta) <= ANCHO_DE_LISTA:
            return corta
        return "[\n" + "".join(f"    {e},\n" for e in elementos) + "]"
    raise TypeError(f"valor sin forma en TOML: {valor!r}")


def a_toml(datos: dict, ruta: tuple[str, ...] = ()) -> str:
    """El texto TOML de `datos`, con una tabla por cada diccionario anidado."""
    valores = [(c, v) for c, v in datos.items() if not isinstance(v, dict)]
    tablas = [(c, v) for c, v in datos.items() if isinstance(v, dict)]
    partes = []
    if ruta and (valores or not tablas):
        partes.append(f"[{'.'.join(clave_toml(c) for c in ruta)}]\n")
    partes += [f"{clave_toml(c)} = {valor_toml(v)}\n" for c, v in valores]
    bloques = ["".join(partes)] if partes else []
    bloques += [a_toml(v, (*ruta, c)) for c, v in tablas]
    return "\n".join(b for b in bloques if b)


def escribir_toml(ruta: Path, datos: dict, cabecera: str) -> None:
    escribir_texto(ruta, f"{cabecera}\n\n{a_toml(datos)}")
