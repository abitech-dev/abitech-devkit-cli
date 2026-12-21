"""La biblioteca, los perfiles y la elección de cada proyecto, sin agente.

Cada pieza tiene una clave neutra (`tech/django.md`, `practices/release/tag.md`,
`skills/<nombre>/SKILL.md`); cada adaptador decide su ruta en el destino.
"""

import hashlib
import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any, cast

from abitech_devkit import config, esquema
from abitech_devkit.config import escribir_toml, leer_json, leer_toml
from abitech_devkit.errores import DevkitError, datos_de_json
from abitech_devkit.fs import IGNORADOS, contenido, disco, orden_alfabetico

CARPETAS = ("tech", "practices", "skills")
# Cada servidor MCP es un JSON con la forma de una entrada de `mcpServers`.
SERVIDORES = "mcp"
# Un valor de `env` o `headers` con este nombre se pasa por variable.
SECRETO = re.compile(r"token|secret|password|passwd|key|auth|credential", re.IGNORECASE)
CREDENCIALES_EN_URL = re.compile(r"://[^/\s:@]+:[^/\s@]+@")
BLOQUEO = "devkit.lock"
CABECERA_DEL_BLOQUEO = "# Generado por devkit apply: la huella de cada pieza adoptada. No se edita."
# Los verbos los entienden como objetivo; un proyecto así no se elegiría solo.
RESERVADOS = ("global", "todo", ".")


def leer_perfil(contexto: config.Contexto, nombre: str, cadena: tuple[str, ...] = ()) -> dict[str, Any]:
    """Reglas, skills, prácticas y servidores MCP de un perfil, con lo que
    hereda por `extends`."""
    if nombre in cadena:
        raise DevkitError(f"ciclo entre perfiles: {' → '.join((*cadena, nombre))}")
    ruta = contexto.ubicar("profiles", f"{nombre}.json") / f"{nombre}.json"
    if not disco().existe(ruta):
        raise DevkitError(f"el perfil «{nombre}» no existe en profiles/")
    perfil = leer_json(ruta)
    reunido: dict[str, set[str]] = {"reglas": set(), "skills": set(), "practicas": set(), "mcp": set()}
    for padre in perfil.get("extends", []):
        for clave, valores in leer_perfil(contexto, padre, (*cadena, nombre)).items():
            reunido[clave] |= set(valores)
    for clave in reunido:
        reunido[clave] |= set(perfil.get(clave, []))
    return reunido


def indice(contexto: config.Contexto) -> dict[str, Path]:
    """Cada archivo de la biblioteca con su clave neutra (`tech/django.md`).

    La clave omite la familia (`tech/backend/`), así que dos reglas con el
    mismo nombre en una capa chocan. El central pisa al pack.
    """
    mapa: dict[str, Path] = {}
    for capa in reversed(contexto.capas("library")):
        mapa |= indice_de(capa)
    return mapa


def indice_de(biblioteca: Path) -> dict[str, Path]:
    mapa: dict[str, Path] = {}
    for carpeta in CARPETAS:
        raiz = biblioteca / carpeta
        for archivo in sorted(disco().debajo(raiz)):
            if not disco().es_archivo(archivo) or IGNORADOS & set(archivo.parts) or archivo.name.endswith(".cases.json"):
                continue
            relativa = archivo.name if carpeta == "tech" else archivo.relative_to(raiz).as_posix()
            clave = f"{carpeta}/{relativa}"
            if clave in mapa:
                raise DevkitError(f"dos archivos de la biblioteca van a {clave}: {mapa[clave]} y {archivo}. "
                                  "Cambie el nombre de uno; en tech/ la familia no distingue la clave.")
            mapa[clave] = archivo
    return mapa


def servidores(contexto: config.Contexto) -> dict[str, Path]:
    """Cada servidor MCP de la biblioteca por su nombre; el central pisa al pack."""
    reunidos: dict[str, Path] = {}
    for capa in reversed(contexto.capas("library")):
        reunidos |= {archivo.stem: archivo for archivo in sorted((capa / SERVIDORES).glob("*.json"))}
    return reunidos


def clave_del_servidor(nombre: str) -> str:
    """La clave del servidor en `devkit.lock`, junto a las demás piezas."""
    return f"{SERVIDORES}/{nombre}.json"


def catalogo(contexto: config.Contexto) -> dict[str, Any]:
    """El catálogo de cada capa; una entrada del central pisa la del pack."""
    reunido: dict[str, Any] = {}
    for capa in reversed(contexto.capas("library")):
        reunido |= leer_json(capa / "catalog.json")
    return reunido


def perfiles(contexto: config.Contexto) -> dict[str, Path]:
    """Cada perfil por su nombre, de la primera capa que lo tiene."""
    reunidos: dict[str, Path] = {}
    for capa in reversed(contexto.capas("profiles")):
        reunidos |= {perfil.stem: perfil for perfil in sorted(capa.glob("*.json"))}
    return dict(sorted(reunidos.items()))


def de_la_pieza(mapa: dict[str, Path], piezas: list[str]) -> dict[str, Path]:
    """Lo del índice que pertenece a esas piezas (una regla o una skill entera)."""
    return {r: a for r, a in mapa.items() if any(r == p or r.startswith(f"{p}/") for p in piezas)}


def es_regla(nombre: str, mapa: dict[str, Path]) -> bool:
    return f"tech/{nombre}.md" in mapa


def es_skill(nombre: str, mapa: dict[str, Path]) -> bool:
    return any(r.startswith(f"skills/{nombre}/") for r in mapa)


def eleccion(configuracion: dict[str, Any], etiqueta: str, mapa: dict[str, Path] | None = None) -> dict[str, Any]:
    """Lo de los perfiles del proyecto (`extends`), con `mas` y sin `menos`.

    `mapa` es el índice de la biblioteca, si ya se calculó.
    """
    entrada = configuracion["proyectos"][etiqueta]
    reunido = {"reglas": set(), "skills": set(),
               "practicas": set(entrada.get("practicas", [])), "mcp": set()}
    contexto = configuracion["contexto"]
    for perfil in entrada.get("extends", []):
        for clave, valores in leer_perfil(contexto, perfil).items():
            reunido[clave] |= valores
    if mapa is None:
        mapa = indice(contexto) if entrada.get("mas") else {}
    del_mcp = servidores(contexto) if entrada.get("mas") else {}
    for nombre in entrada.get("mas", []):
        reunido[tipo_de(nombre, mapa, del_mcp)].add(nombre)
    for nombre in entrada.get("menos", []):
        for valores in (reunido["reglas"], reunido["skills"], reunido["mcp"]):
            valores.discard(nombre)
    return {clave: sorted(valores) for clave, valores in reunido.items()}


def tipo_de(nombre: str, mapa: dict[str, Path], del_mcp: dict[str, Path]) -> str:
    """La lista de la elección a la que va un nombre de `mas`; la regla gana."""
    if es_regla(nombre, mapa):
        return "reglas"
    if es_skill(nombre, mapa):
        return "skills"
    return "mcp" if nombre in del_mcp else "reglas"


def servidores_de(configuracion: dict[str, Any], etiqueta: str) -> dict[str, Path]:
    """Los servidores MCP que lleva el proyecto, con su archivo."""
    disponibles = servidores(configuracion["contexto"])
    return {nombre: disponibles[nombre] for nombre in eleccion(configuracion, etiqueta)["mcp"]
            if nombre in disponibles}


def piezas_de(configuracion: dict[str, Any], etiqueta: str, mapa: dict[str, Path] | None = None) -> list[str]:
    """Claves de la biblioteca que lleva el proyecto."""
    elegido = eleccion(configuracion, etiqueta, mapa)
    return ([f"tech/{nombre}.md" for nombre in elegido["reglas"]]
            + [f"practices/{nombre}.md" for nombre in elegido["practicas"]]
            + [f"skills/{nombre}" for nombre in elegido["skills"]])


def requisitos_faltantes(reunido: dict[str, Any], elegidos: set[str]) -> list[str]:
    """Lo que `elegidos` requiere en el catálogo, también de forma indirecta,
    y no lleva."""
    faltan: set[str] = set()
    pendientes = list(elegidos)
    while pendientes:
        for requisito in reunido.get(pendientes.pop(), {}).get("requiere", []):
            if requisito not in elegidos | faltan:
                faltan.add(requisito)
                pendientes.append(requisito)
    return sorted(faltan)


def rechazo_del_nombre(nombre: str) -> str | None:
    """Por qué `nombre` no sirve para un proyecto, o nada si sirve."""
    if nombre in RESERVADOS:
        return "el nombre está reservado para los objetivos de los verbos (global, todo y .)"
    patron = esquema.cargar("devkit")["properties"]["proyectos"]["propertyNames"]["pattern"]
    if not re.search(patron, nombre):
        return "el nombre solo admite letras, números, guion y guion bajo, sin empezar por guion"
    return None


def revisar(configuracion: dict[str, Any]) -> list[str]:
    """Errores de cada organización, cada una revisada con su contexto."""
    errores = [error for organizacion in config.cargadas(configuracion) for error in revisar_organizacion(organizacion)]
    return list(dict.fromkeys(errores))


def revisar_organizacion(configuracion: dict[str, Any]) -> list[str]:
    """Errores de esquemas, nombres, perfiles y catálogo de una organización."""
    contexto = configuracion["contexto"]
    reunido, mapa = catalogo(contexto), indice(contexto)
    archivo = configuracion["raiz"] / config.CONFIGURACION
    errores = config.rutas_de_maquina(configuracion["escrito"], archivo)
    escrito = config.sin_rutas_de_maquina(configuracion["escrito"])
    proyectos = escrito.pop("proyectos", {})
    errores += esquema.validar(escrito, esquema.cargar("devkit"), str(archivo))
    errores += esquema.validar(reunido, esquema.cargar("catalogo"), "catálogo")
    errores += revisar_bloqueos(configuracion)
    rutas = configuracion["global"].get("rutas", [])
    errores += [f"global: la ruta personal «{r}» no está en rutas"
                for r in configuracion["global"].get("rutas_personales", []) if r not in rutas]
    errores += [f"proyecto «{etiqueta}»: {rechazo}" for etiqueta in configuracion["proyectos"]
                if (rechazo := rechazo_del_nombre(etiqueta))]
    de_un_proyecto = esquema.cargar("devkit")["properties"]["proyectos"]["additionalProperties"]
    for etiqueta, entrada in proyectos.items():
        errores += esquema.validar(entrada, de_un_proyecto, etiqueta)
    for etiqueta in configuracion["proyectos"]:
        try:
            elegido = eleccion(configuracion, etiqueta, mapa)
        except DevkitError as error:
            errores.append(f"{etiqueta}: {error}")
            continue
        errores += nombres_desconocidos(configuracion, etiqueta, mapa)
        ids = {r.removesuffix(".md") for r in piezas_de(configuracion, etiqueta, mapa)}
        for practica in elegido["practicas"]:
            if f"practices/{practica}.md" not in mapa:
                errores.append(f"{etiqueta}: la práctica «{practica}» no existe en la biblioteca")
        for identificador in sorted(ids):
            datos = reunido.get(identificador, {})
            errores += [f"{etiqueta}: {identificador} requiere {r}" for r in datos.get("requiere", []) if r not in ids]
            errores += [f"{etiqueta}: {identificador} choca con {c}" for c in datos.get("choca_con", []) if c in ids]
    for identificador, datos in sorted(reunido.items()):
        if identificador == "$schema":
            continue
        for pieza in sorted({identificador, *datos.get("requiere", []), *datos.get("choca_con", [])}):
            if f"{pieza}.md" not in mapa:
                errores.append(f"catálogo: {pieza} no existe")
    for capa in contexto.capas("library"):
        for suelta in sorted((capa / "tech").glob("*.md")):
            errores.append(f"biblioteca: tech/{suelta.name} no tiene familia")
    for nombre, perfil in perfiles(contexto).items():
        datos = leer_json(perfil)
        errores += esquema.validar(datos, esquema.cargar("perfil"), f"perfil {nombre}")
        errores += [f"perfil {nombre}: «{r}» no es una regla de la biblioteca"
                    for r in datos.get("reglas", []) if f"tech/{r}.md" not in mapa]
        errores += [f"perfil {nombre}: «{s}» no es una skill de la biblioteca"
                    for s in datos.get("skills", []) if not any(k.startswith(f"skills/{s}/") for k in mapa)]
        errores += [f"perfil {nombre}: «{m}» no es un servidor MCP de la biblioteca"
                    for m in datos.get("mcp", []) if m not in servidores(contexto)]
    return errores + revisar_servidores(contexto)


def revisar_servidores(contexto: config.Contexto) -> list[str]:
    """La forma de cada servidor MCP y que no lleve secretos escritos."""
    errores = []
    for nombre, archivo in servidores(contexto).items():
        ruta = f"biblioteca: {clave_del_servidor(nombre)}"
        datos = leer_json(archivo)
        errores += esquema.validar(datos, esquema.cargar("mcp"), ruta)
        for campo in ("env", "headers"):
            valores = datos.get(campo, {}) if isinstance(datos.get(campo), dict) else {}
            errores += [f"{ruta} lleva un valor literal en {campo}.{clave}; use ${{VARIABLE}}"
                        for clave, valor in valores.items()
                        if SECRETO.search(clave) and isinstance(valor, str) and "${" not in valor]
        textos = [datos.get("url"), *datos.get("args", [])] if isinstance(datos.get("args", []), list) else []
        if any(isinstance(texto, str) and CREDENCIALES_EN_URL.search(texto) for texto in textos):
            errores.append(f"{ruta} lleva credenciales en una URL; use ${{VARIABLE}}")
    return errores


def nombres_desconocidos(configuracion: dict[str, Any], etiqueta: str, mapa: dict[str, Path]) -> list[str]:
    """Lo de `mas` y `menos` ausente de la biblioteca, como `tech/python` por `python`."""
    entrada, del_mcp = configuracion["proyectos"][etiqueta], servidores(configuracion["contexto"])
    return [f"{etiqueta}: «{nombre}» no es una regla, una skill ni un servidor MCP de la biblioteca"
            for nombre in entrada.get("mas", []) + entrada.get("menos", [])
            if not es_regla(nombre, mapa) and not es_skill(nombre, mapa) and nombre not in del_mcp]


def errores_del_proyecto(configuracion: dict[str, Any], etiqueta: str) -> list[str]:
    """Los errores de `revisar` de un proyecto, sin su nombre delante."""
    return del_proyecto(revisar(config.organizacion_de(configuracion, etiqueta)), etiqueta)


def generales(errores: list[str], proyectos: Iterable[str]) -> list[str]:
    """Los errores de la biblioteca, el catálogo y los perfiles, que no
    nombran a ninguno de los proyectos."""
    prefijos = tuple(p for e in proyectos for p in (f"{e}: ", f"{e}."))
    return [error for error in errores if not error.startswith(prefijos)]


def del_proyecto(errores: list[str], etiqueta: str) -> list[str]:
    """Los errores que nombran al proyecto, sin su nombre delante."""
    prefijos = (f"{etiqueta}: ", f"{etiqueta}.")
    return [error.removeprefix(next(p for p in prefijos if error.startswith(p)))
            for error in errores if error.startswith(prefijos)]


def revisar_bloqueos(configuracion: dict[str, Any]) -> list[str]:
    """Cada `devkit.lock` contra su esquema."""
    rutas = {ruta_del_bloqueo(configuracion, etiqueta) for etiqueta in configuracion["proyectos"]}
    errores = []
    for ruta in sorted(r for r in rutas if disco().existe(r)):
        errores += esquema.validar(leer_toml(ruta), esquema.cargar("devkit-lock"), str(ruta))
    return errores


def huella(archivos_de_la_pieza: list[Path]) -> str:
    """Hash del contenido; una skill suma sus archivos en orden alfabético
    sin distinguir mayúsculas, para que la huella sea igual en todo sistema."""
    digesto = hashlib.sha256()
    for archivo in sorted(archivos_de_la_pieza, key=orden_alfabetico):
        digesto.update(contenido(archivo))
    return digesto.hexdigest()


def ruta_del_bloqueo(configuracion: dict[str, Any], etiqueta: str) -> Path:
    """El `devkit.lock` del repositorio de la organización que guarda el proyecto."""
    return config.carpeta_del_proyecto(configuracion, etiqueta).parent.parent / BLOQUEO


def adoptado(configuracion: dict[str, Any], etiqueta: str) -> dict[str, str]:
    """La huella de cada pieza de la biblioteca cuando el proyecto la adoptó."""
    ruta = ruta_del_bloqueo(configuracion, etiqueta)
    return cast(dict[str, str], leer_toml(ruta).get("proyectos", {}).get(etiqueta, {}).get("biblioteca", {}))


def escribir_bloqueo(configuracion: dict[str, Any], etiqueta: str, solo: Iterable[str] | None = None) -> None:
    """Huella de cada pieza de la biblioteca que el proyecto adoptó. Con
    `solo`, cambia la de esas piezas y deja las demás como estaban."""
    huellas = {pieza: huella(archivos) for pieza, archivos in adoptables(configuracion, etiqueta).items()}
    ruta = ruta_del_bloqueo(configuracion, etiqueta)
    proyectos = leer_toml(ruta).get("proyectos", {})
    if solo is not None:
        previas = proyectos.get(etiqueta, {}).get("biblioteca", {})
        elegidas = set(solo)
        reunidas = {**previas, **{p: h for p, h in huellas.items() if p in elegidas}}
        huellas = {p: reunidas[p] for p in [*huellas, *previas] if p in reunidas}
    proyectos[etiqueta] = {"biblioteca": huellas}
    escribir_toml(ruta, {"version": 1, "proyectos": dict(sorted(proyectos.items()))}, CABECERA_DEL_BLOQUEO)


def adoptables(configuracion: dict[str, Any], etiqueta: str,
               mapa: dict[str, Path] | None = None) -> dict[str, list[Path]]:
    """Los archivos de cada pieza que el proyecto adopta, servidores MCP incluidos."""
    mapa = indice(configuracion["contexto"]) if mapa is None else mapa
    piezas = {pieza: list(suyos.values()) for pieza in piezas_de(configuracion, etiqueta, mapa)
              if (suyos := de_la_pieza(mapa, [pieza]))}
    return piezas | {clave_del_servidor(nombre): [archivo]
                     for nombre, archivo in servidores_de(configuracion, etiqueta).items()}


def bloqueos_desfasados(configuracion: dict[str, Any]) -> list[str]:
    """Un error por proyecto cuyo `devkit.lock` difiere, en las piezas de un
    pack, de lo que escribiría `apply` con los packs instalados. Un proyecto
    sin entrada en `devkit.lock` no aplicó aún y no cuenta."""
    errores = []
    for organizacion in config.cargadas(configuracion):
        mapa, propia = indice(organizacion["contexto"]), organizacion["contexto"].biblioteca
        conocidas = set(mapa) | {clave_del_servidor(n) for n in servidores(organizacion["contexto"])}
        for etiqueta in organizacion["proyectos"]:
            # Sin huella, el proyecto aún no aplicó nada que pueda quedar atrás.
            if etiqueta not in leer_toml(ruta_del_bloqueo(organizacion, etiqueta)).get("proyectos", {}):
                continue
            try:
                elegidas = adoptables(organizacion, etiqueta, mapa)
            except DevkitError:
                continue
            # La biblioteca del central cambia con `save`; ir por delante de lo
            # adoptado es el estado normal de un proyecto que no aplicó aún.
            del_pack = {pieza: archivos for pieza, archivos in elegidas.items()
                        if not any(a.is_relative_to(propia) for a in archivos)}
            esperadas = {pieza: huella(archivos) for pieza, archivos in del_pack.items()}
            guardadas = {pieza: valor for pieza, valor in adoptado(organizacion, etiqueta).items()
                         if pieza in del_pack or not (pieza in conocidas or de_la_pieza(mapa, [pieza]))}
            distintas = sorted(p for p in esperadas.keys() | guardadas.keys() if esperadas.get(p) != guardadas.get(p))
            if distintas:
                errores.append(f"{etiqueta}: {BLOQUEO} no corresponde a los packs instalados en "
                               f"{', '.join(distintas)}. Con la versión de requirements.txt instalada, corra "
                               f"`devkit apply {etiqueta}` y suba {BLOQUEO} en el mismo PR que la versión.")
    return errores


def casos_de_la_biblioteca(configuracion: dict[str, Any], etiqueta: str) -> list[dict[str, Any]]:
    """Casos de comportamiento de las reglas elegidas; viven junto a cada una."""
    mapa, casos = indice(configuracion["contexto"]), []
    for pieza in piezas_de(configuracion, etiqueta):
        if pieza in mapa and (archivo := mapa[pieza].with_suffix(".cases.json")).exists():
            casos += datos_de_json(archivo.read_text(encoding="utf-8"), archivo)
    return casos
