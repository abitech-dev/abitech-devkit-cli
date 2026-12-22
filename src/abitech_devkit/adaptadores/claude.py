"""Adaptador de Claude Code para `~/.claude` y cada proyecto.

Un proyecto privado queda fuera de su git y usa la base de `~/.claude`.
Uno compartido se versiona para el equipo con una copia literal de la base.
"""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from abitech_devkit import config, paquetes
from abitech_devkit.adaptadores import validador_claude
from abitech_devkit.biblioteca import (
    SERVIDORES,
    adoptado,
    casos_de_la_biblioteca,
    de_la_pieza,
    eleccion,
    escribir_bloqueo,
    huella,
    indice,
    piezas_de,
    servidores_de,
)
from abitech_devkit.config import escribir_json, leer_json
from abitech_devkit.errores import DevkitError
from abitech_devkit.fs import (
    IGNORADOS,
    archivos,
    diferencias,
    disco,
    escribir_texto,
    espejar,
    leer_texto,
    mismo_contenido,
)
from abitech_devkit.git import (
    es_de_wsl,
    excluir_de_git,
    ignorados,
    incluir_en_git,
    partes_de_wsl,
    ruta_en_wsl,
    versionados,
)
from abitech_devkit.maquina import expandir, python_de_hooks
from abitech_devkit.texto import contar

NOMBRE = "claude"
API_VERSION = 2
CAPACIDADES = frozenset({"reglas_por_ruta", "skills", "hooks", "subagentes"})
DESTINOS_DE_LA_BIBLIOTECA = {"tech": "rules/tech", "practices": "rules/practices", "skills": "skills"}
RUTAS_DE_PROYECTO = ["CLAUDE.md", ".claude"]
# Se genera en cada `apply` desde la elección; no se guarda.
ELECCION = f".claude/{validador_claude.ELECCION}"
EXCLUIDAS_DE_GIT = ["CLAUDE.md", "CLAUDE.local.md", ".claude/"]
# Ajustes de la base que un proyecto compartido lleva para su equipo.
AJUSTES_DE_LA_BASE = ("enabledPlugins", "extraKnownMarketplaces")
# La carpeta personal cambia por máquina; se guarda con esta marca.
MARCA_HOME = "{CLAUDE_HOME}"
# Claude Code lo carga y nadie lo versiona; guarda lo de esta máquina.
PUNTERO_LOCAL = "CLAUDE.local.md"
# Llevan rutas de esta máquina; un compartido versiona todo lo demás.
LOCALES_DEL_COMPARTIDO = [PUNTERO_LOCAL, ".claude/settings.local.json"]
INICIO_DEL_PUNTERO, FIN_DEL_PUNTERO = "<!-- devkit:inicio -->", "<!-- devkit:fin -->"
# Lo propio de Claude Code vive en agents/claude/ y no en global/.
# Cada archivo sale de la primera capa que lo tiene.
PROPIAS_DE_CLAUDE = ("agents", "settings.json")
# Claude Code lee los servidores MCP del proyecto de este archivo.
MCP = ".mcp.json"
# El probador de casos que corre `test`; lo trae un pack.
PROBADOR = "skills/configuring-ai-setup/scripts/check_rule_behavior.py"


def en_claude(clave: str) -> str:
    """La ruta en `.claude/` de una clave de la biblioteca (`tech/x.md`)."""
    carpeta, resto = clave.split("/", 1)
    return f"{DESTINOS_DE_LA_BIBLIOTECA[carpeta]}/{resto}"


def ruta_nueva_en_la_biblioteca(contexto: config.Contexto, relativa: str) -> Path:
    """Dónde guardar lo que aún no existe; una regla nueva queda sin familia."""
    for carpeta, destino in DESTINOS_DE_LA_BIBLIOTECA.items():
        if relativa.startswith(f"{destino}/"):
            return contexto.biblioteca / carpeta / relativa.removeprefix(f"{destino}/")
    raise ValueError(f"{relativa} no es una ruta de la biblioteca")


def origen_de(contexto: config.Contexto, ruta: str) -> Path:
    """La carpeta que guarda esa ruta de la base, en el central o en un pack."""
    if ruta in PROPIAS_DE_CLAUDE:
        return contexto.ubicar("agents", f"claude/{ruta}") / "claude"
    return contexto.ubicar("global", ruta)


def por_origen(contexto: config.Contexto, rutas: list[str]) -> dict[Path, tuple[list[str], set[str]]]:
    """Las rutas de cada capa y lo que otra capa le quita.
    Lo que solo está en el destino pertenece a la primera capa que tiene la ruta."""
    grupos: dict[Path, tuple[list[str], set[str]]] = {}
    for ruta in rutas:
        principal = origen_de(contexto, ruta)
        grupos.setdefault(principal, ([], set()))[0].append(ruta)
        if ruta in PROPIAS_DE_CLAUDE:
            continue
        for relativa, capa in sorted(contexto.repartir("global", ruta).items()):
            if capa != principal:
                grupos[principal][1].add(relativa)
                grupos.setdefault(capa, ([], set()))[0].append(relativa)
    return grupos


def home_global(configuracion: dict[str, Any]) -> Path:
    return expandir(configuracion["global"]["destino"])


def ruta_para_hooks(destino: Path) -> str:
    """La carpeta del destino como la ve quien corre sus hooks."""
    return partes_de_wsl(destino)[1] if es_de_wsl(destino) else destino.as_posix()


def ajustes_por_capa(contexto: config.Contexto) -> list[tuple[Path, dict[str, Any]]]:
    """El `settings.json` de cada capa que lo trae, de mayor a menor prioridad."""
    rutas = [capa / "claude" / "settings.json" for capa in contexto.capas("agents")]
    return [(ruta, leer_json(ruta)) for ruta in rutas if disco().existe(ruta)]


def ajustes_guardados(contexto: config.Contexto) -> dict[str, Any]:
    """Cada clave de primer nivel sale de la primera capa que la trae."""
    reunidos: dict[str, Any] = {}
    for _, datos in reversed(ajustes_por_capa(contexto)):
        reunidos.update(datos)
    return reunidos


def capa_de_la_clave(contexto: config.Contexto, clave: str) -> Path:
    """El `settings.json` que trae la clave; si ninguno, el del central."""
    return next((ruta for ruta, datos in ajustes_por_capa(contexto) if clave in datos),
                contexto.capas("agents")[0] / "claude" / "settings.json")


def con_interprete(ajustes: dict[str, Any], antes: str, despues: str) -> dict[str, Any]:
    """Cambia el intérprete `antes` de cada hook por `despues`, sea el comando
    entero o su primera palabra en la forma de shell; devuelve los ajustes."""
    for grupos in ajustes.get("hooks", {}).values():
        for grupo in grupos:
            for hook in grupo.get("hooks", []):
                comando = hook.get("command")
                if comando == antes:
                    hook["command"] = despues
                elif isinstance(comando, str) and comando.startswith(f"{antes} "):
                    hook["command"] = despues + comando.removeprefix(antes)
    return ajustes


def ajustes_del_repositorio(configuracion: dict[str, Any], destino: Path) -> dict[str, Any]:
    """El `settings.json` guardado, con las rutas y el python de ese destino."""
    guardados = ajustes_guardados(configuracion["contexto"])
    con_rutas: dict[str, Any] = json.loads(json.dumps(guardados).replace(MARCA_HOME, ruta_para_hooks(destino)))
    return con_interprete(con_rutas, "python", python_de_hooks(destino))


def ajustes_distintos(configuracion: dict[str, Any], destino: Path) -> list[str]:
    """Claves administradas del `settings.json` del destino distintas del repositorio."""
    vivos, nuevo = leer_json(destino / "settings.json"), ajustes_del_repositorio(configuracion, destino)
    return [c for c in configuracion["global"].get("claves_de_ajustes", []) if vivos.get(c) != nuevo.get(c)]


def ajustes_globales(configuracion: dict[str, Any], sentido: str, destino: Path | None = None) -> bool:
    """Solo las claves administradas de `settings.json`, cada una en la capa que la trae."""
    contexto = configuracion["contexto"]
    destino = destino or home_global(configuracion)
    vivos_ruta = destino / "settings.json"
    vivos = leer_json(vivos_ruta)
    if sentido == "save":
        claves, home = configuracion["global"].get("claves_de_ajustes", []), ruta_para_hooks(destino)
        editados = json.loads(json.dumps({c: vivos[c] for c in claves if c in vivos}).replace(home, MARCA_HOME))
        con_interprete(editados, python_de_hooks(destino), "python")
        previos = dict(ajustes_por_capa(contexto))
        nuevos = {ruta: dict(datos) for ruta, datos in previos.items()}
        for clave in claves:
            capa = nuevos.setdefault(capa_de_la_clave(contexto, clave), {})
            if clave in editados:
                capa[clave] = editados[clave]
            else:
                capa.pop(clave, None)
        cambiadas = [ruta for ruta, datos in nuevos.items() if datos != previos.get(ruta, {})]
        for ruta in cambiadas:
            escribir_json(ruta, nuevos[ruta])
        return bool(cambiadas)
    distintas = ajustes_distintos(configuracion, destino)
    if not distintas:
        return False
    nuevo = ajustes_del_repositorio(configuracion, destino)
    for clave in distintas:
        if clave in nuevo:
            vivos[clave] = nuevo[clave]
        else:
            vivos.pop(clave, None)
    escribir_json(vivos_ruta, vivos)
    return True


def linea_de_ajustes(configuracion: dict[str, Any], destino: Path) -> list[str]:
    """La diferencia de `settings.json` como la muestra `status`, si la hay."""
    distintas = ajustes_distintos(configuracion, destino)
    return [f"distintos: settings.json ({', '.join(distintas)})"] if distintas else []


def rutas_del_equipo(configuracion: dict[str, Any]) -> list[str]:
    """Rutas de la base que copia un compartido; las personales quedan en ~/.claude."""
    personales = set(configuracion["global"].get("rutas_personales", []))
    return [r for r in configuracion["global"]["rutas"] if r not in personales]


def base_para_proyecto(configuracion: dict[str, Any]) -> set[str]:
    """Archivos de la base global que un proyecto compartido lleva copiados."""
    contexto = configuracion["contexto"]
    return {f".claude/{r}" for origen, (rutas, ajenos) in por_origen(contexto, rutas_del_equipo(configuracion)).items()
            for r in archivos(origen, rutas, ajenos)}


def copiar_base(configuracion: dict[str, Any], proyecto: Path) -> int:
    """Copia literal de la base en un compartido, con hooks de ruta del proyecto."""
    contexto = configuracion["contexto"]
    cambios = 0
    rutas_globales = rutas_del_equipo(configuracion)
    # `rules/tech/` reúne la base y la biblioteca; el espejo no toca la biblioteca.
    de_la_biblioteca_en_claude = {en_claude(r) for r in indice(contexto)}
    for ruta in rutas_globales:
        grupos = por_origen(contexto, [ruta])
        if ruta == "hooks":
            for origen, (rutas, ajenos) in grupos.items():
                for script in archivos(origen, rutas, ajenos):
                    copia = proyecto / ".claude" / script
                    if not disco().existe(copia) or not mismo_contenido(origen / script, copia):
                        disco().copiar(origen / script, copia)
                        cambios += 1
        elif disco().existe(origen_de(contexto, ruta) / ruta):
            cambios += sum(espejar(origen, proyecto / ".claude", rutas, de_la_biblioteca_en_claude | ajenos)
                           for origen, (rutas, ajenos) in grupos.items())
    base = json.loads(json.dumps(ajustes_guardados(contexto))
                      .replace(f"{MARCA_HOME}/hooks/", "${CLAUDE_PROJECT_DIR}/.claude/hooks/"))
    # Un plugin personal se queda en ~/.claude; el equipo no lo recibe.
    for plugin in configuracion["global"].get("plugins_personales", []):
        base.get("enabledPlugins", {}).pop(plugin, None)
        mercado = plugin.split("@", 1)[-1]
        if not any(p.endswith(f"@{mercado}") for p in base.get("enabledPlugins", {})):
            base.get("extraKnownMarketplaces", {}).pop(mercado, None)
    ajustes_ruta = proyecto / ".claude" / "settings.json"
    ajustes = leer_json(ajustes_ruta)
    distintas = [c for c in ("hooks", *AJUSTES_DE_LA_BASE) if base.get(c) and ajustes.get(c) != base[c]]
    if distintas:
        ajustes.update({c: base[c] for c in distintas})
        escribir_json(ajustes_ruta, ajustes)
        cambios += 1
    # La base global de esta máquina no se carga dos veces.
    home = home_global(configuracion).as_posix().split(":", 1)[-1]
    locales_ruta = proyecto / ".claude" / "settings.local.json"
    locales = leer_json(locales_ruta)
    # Una ruta de `rutas` nombra una carpeta o una sola regla.
    exclusiones = [f"**{home}/{r}" + ("" if r.endswith(".md") else "/**")
                   for r in rutas_globales if r.startswith("rules/")]
    if locales.get("claudeMdExcludes") != exclusiones:
        locales["claudeMdExcludes"] = exclusiones
        escribir_json(locales_ruta, locales)
        cambios += 1
    return cambios


def escribir_puntero_local(proyecto: Path, etiqueta: str, repositorio: Path) -> bool:
    """Deja en `CLAUDE.local.md` dónde se guarda la configuración del proyecto."""
    guardado, devkit = repositorio.as_posix(), "devkit"
    # Dentro de WSL se llama al `devkit` de Windows, que ve las rutas de Windows.
    if es_de_wsl(proyecto):
        guardado, devkit = ruta_en_wsl(repositorio), "devkit.exe"
    bloque = "\n".join([
        INICIO_DEL_PUNTERO,
        "## Configuración de los agentes",
        "",
        f"`CLAUDE.md` y `.claude/` de este proyecto se guardan en `{guardado}`",
        f"con el nombre `{etiqueta}`. Tras editarlos aquí:",
        "",
        "```bash",
        f"{devkit} check {etiqueta}",
        f"{devkit} save {etiqueta} --si",
        "```",
        "",
        f"Sin `--si`, `{devkit} save {etiqueta}` solo muestra lo que guardaría.",
        f"`{devkit} plan {etiqueta}` muestra qué cambiaría la versión guardada y",
        f"`{devkit} apply {etiqueta} --si` la trae, pisando lo editado sin guardar.",
        FIN_DEL_PUNTERO,
    ])
    ruta = proyecto / PUNTERO_LOCAL
    actual = leer_texto(ruta) if disco().existe(ruta) else ""
    if INICIO_DEL_PUNTERO in actual and FIN_DEL_PUNTERO in actual:
        antes, resto = actual.split(INICIO_DEL_PUNTERO, 1)
        nuevo = antes + bloque + resto.split(FIN_DEL_PUNTERO, 1)[1]
    else:
        nuevo = (actual.rstrip("\n") + "\n\n" if actual.strip() else "") + bloque + "\n"
    if nuevo == actual:
        return False
    escribir_texto(ruta, nuevo)
    return True


def ignorados_del_compartido(proyecto: Path) -> list[str]:
    """Lo que un proyecto compartido debe versionar y su `.gitignore` tapa."""
    deben = archivos(proyecto, RUTAS_DE_PROYECTO, {".claude/settings.local.json"})
    fuera = ignorados(proyecto, sorted(deben))
    # Una carpeta entera tapada se nombra una vez.
    return sorted({"/".join(ruta.split("/")[:2]) for ruta in fuera})


def sin_hooks_de_la_base(contexto: config.Contexto, hooks: dict[str, Any]) -> dict[str, Any]:
    """Los hooks propios del proyecto, sin los que llaman a un script de la base."""
    scripts = {Path(r).name for origen, (rutas, ajenos) in por_origen(contexto, ["hooks"]).items()
               for r in archivos(origen, rutas, ajenos)}

    def es_de_la_base(hook: dict[str, Any]) -> bool:
        return any(Path(str(arg)).name in scripts for arg in hook.get("args", []))

    propios = {}
    for evento, grupos in hooks.items():
        quedan = [{**grupo, "hooks": [h for h in grupo.get("hooks", []) if not es_de_la_base(h)]}
                  for grupo in grupos]
        quedan = [grupo for grupo in quedan if grupo["hooks"]]
        if quedan:
            propios[evento] = quedan
    return propios


def quitar_carpetas_vacias(carpeta: Path, tope: Path) -> None:
    """Sube desde `carpeta` borrando las que quedaron sin archivos administrados."""
    while carpeta != tope and tope in carpeta.parents:
        restos = [r for r in disco().hijos(carpeta) if r.name not in IGNORADOS]
        if restos:
            return
        disco().quitar_arbol(carpeta)
        carpeta = carpeta.parent


def quitar_base(configuracion: dict[str, Any], proyecto: Path) -> int:
    """Quita las copias de la base de un privado, que usa la global."""
    contexto = configuracion["contexto"]
    cambios = 0
    for relativa in base_para_proyecto(configuracion):
        copia = proyecto / relativa
        if disco().existe(copia):
            disco().borrar(copia)
            cambios += 1
            quitar_carpetas_vacias(copia.parent, proyecto / ".claude")
    for nombre, claves in (("settings.json", ("hooks", *AJUSTES_DE_LA_BASE)),
                           ("settings.local.json", ("claudeMdExcludes",))):
        ruta = proyecto / ".claude" / nombre
        ajustes = leer_json(ruta)
        antes = json.dumps(ajustes, sort_keys=True)
        for clave in claves:
            if clave == "hooks" and ajustes.get("hooks"):
                ajustes["hooks"] = sin_hooks_de_la_base(contexto, ajustes["hooks"])
                if not ajustes["hooks"]:
                    ajustes.pop("hooks")
            else:
                ajustes.pop(clave, None)
        if json.dumps(ajustes, sort_keys=True) != antes:
            escribir_json(ruta, ajustes) if ajustes else disco().borrar(ruta)
            cambios += 1
    return cambios


def escribir_eleccion(configuracion: dict[str, Any], etiqueta: str, proyecto: Path) -> None:
    """Las prácticas elegidas, visibles para la IA en toda sesión.

    Reglas, skills y perfiles no se listan porque cargan al tocar sus archivos
    y listarlos costaría en cada sesión.
    """
    ruta = proyecto / ELECCION
    practicas = eleccion(configuracion, etiqueta)["practicas"]
    if not practicas:
        if disco().existe(ruta):
            disco().borrar(ruta)
        return
    lineas = ["# Elección del proyecto", "",
              "Generado desde el repositorio de configuración de la organización;",
              "no se edita aquí.", "", "Prácticas elegidas:", "",
              *[f"- {practica}" for practica in practicas], ""]
    escribir_texto(ruta, "\n".join(lineas))


def de_la_biblioteca(configuracion: dict[str, Any], proyecto: Path) -> set[str]:
    """Archivos del proyecto que son copia de la biblioteca o deberían serlo."""
    contexto = configuracion["contexto"]
    tecnicas = archivos(proyecto, [".claude/rules/tech", ".claude/rules/practices"]) - base_para_proyecto(configuracion)
    skills = {f".claude/{en_claude(r)}" for r in indice(contexto) if r.startswith("skills/")}
    return tecnicas | {r for r in archivos(proyecto, [".claude/skills"]) if r in skills}


def sincronizar_biblioteca(configuracion: dict[str, Any], etiqueta: str, proyecto: Path, accion: str) -> list[str]:
    """Estado, guardado o copia de la parte de la biblioteca de un proyecto."""
    contexto = configuracion["contexto"]
    elegidas = piezas_de(configuracion, etiqueta)
    # Cada pieza elegida con su ruta en `.claude/`; las comparaciones van en rutas.
    piezas = {en_claude(e): e for e in elegidas}
    claude = proyecto / ".claude"
    elegidos = de_la_pieza(indice(contexto), elegidas)
    en_destino = {en_claude(clave): archivo for clave, archivo in elegidos.items()}
    en_proyecto = archivos(claude, list(piezas))
    cambios = {"solo en la biblioteca": sorted(set(en_destino) - en_proyecto),
               "solo en el proyecto": sorted(en_proyecto - set(en_destino)),
               "distintos": [r for r in sorted(set(en_destino) & en_proyecto)
                             if not mismo_contenido(en_destino[r], claude / r)]}

    def elegida(relativa: str) -> bool:
        return any(relativa == r or relativa.startswith(f"{r}/") for r in piezas)

    if accion == "status":
        sobrantes = sorted(r.removeprefix(".claude/") for r in de_la_biblioteca(configuracion, proyecto)
                           if not elegida(r.removeprefix(".claude/")))
        adoptadas = adoptado(configuracion, etiqueta)
        lineas = []
        for tipo, lista in cambios.items():
            for relativa in lista:
                pieza = next((p for r, p in piezas.items() if relativa == r or relativa.startswith(f"{r}/")), relativa)
                if tipo == "distintos" and pieza in adoptadas:
                    actual = huella(list(de_la_pieza(elegidos, [pieza]).values()))
                    tipo = "biblioteca más nueva que lo adoptado" if actual != adoptadas[pieza] else "editada en el proyecto"
                lineas.append(f"{tipo}: {relativa}")
        return lineas + [f"no elegido por el proyecto: {r}" for r in sobrantes]
    if accion == "save":
        # Lo que falta en el proyecto sigue en la biblioteca, que es de todos.
        adoptadas = adoptado(configuracion, etiqueta)

        def adoptada(relativa: str) -> bool:
            return any(p in adoptadas for r, p in piezas.items() if relativa == r or relativa.startswith(f"{r}/"))

        # Sin adopción previa, lo distinto es una copia antigua y no una edición.
        antiguas = [r for r in cambios["distintos"] if not adoptada(r)]
        nuevos = cambios["solo en el proyecto"] + [r for r in cambios["distintos"] if r not in antiguas]
        for relativa in nuevos:
            destino = en_destino.get(relativa) or ruta_nueva_en_la_biblioteca(contexto, relativa)
            disco().copiar(claude / relativa, destino)
        mensajes = [f"biblioteca: {contar(len(nuevos), 'archivo guardado')}"] if nuevos else []
        return mensajes + [f"ATENCIÓN: {r} difiere de la biblioteca sin haberla adoptado; no se guarda"
                           for r in antiguas]
    for relativa in cambios["solo en el proyecto"]:
        disco().borrar(claude / relativa)
    for relativa in cambios["solo en la biblioteca"] + cambios["distintos"]:
        disco().copiar(en_destino[relativa], claude / relativa)
    total = sum(len(lista) for lista in cambios.values())
    for relativa in piezas:
        disco().quitar_vacias(claude / relativa)
    for relativa in de_la_biblioteca(configuracion, proyecto):
        if not elegida(relativa.removeprefix(".claude/")):
            retirado = proyecto / relativa
            disco().borrar(retirado)
            total += 1
            if not disco().hijos(retirado.parent):
                disco().quitar_carpeta(retirado.parent)
    return [f"biblioteca copiada ({contar(total, 'cambio')})"] if total else []


def sincronizar_mcp(configuracion: dict[str, Any], etiqueta: str, proyecto: Path, accion: str) -> list[str]:
    """Estado o copia de los servidores MCP elegidos en `.mcp.json`.

    Solo toca los servidores que eligió el proyecto según `devkit.lock`; los
    demás son del proyecto. `save` no los guarda, porque viven en la biblioteca.
    """
    if accion == "save":
        return []
    elegidos = {nombre: {c: v for c, v in leer_json(archivo).items() if c != "$schema"}
                for nombre, archivo in servidores_de(configuracion, etiqueta).items()}
    previos = {clave.removeprefix(f"{SERVIDORES}/").removesuffix(".json")
               for clave in adoptado(configuracion, etiqueta) if clave.startswith(f"{SERVIDORES}/")}
    ruta = proyecto / MCP
    escrito = leer_json(ruta) if disco().existe(ruta) else {}
    actuales = escrito.get("mcpServers", {})
    retirados = sorted((previos - elegidos.keys()) & actuales.keys())
    if accion == "status":
        return ([f"servidor MCP sin aplicar: {n}" for n in elegidos if n not in actuales]
                + [f"servidor MCP distinto: {n}" for n in elegidos if n in actuales and actuales[n] != elegidos[n]]
                + [f"servidor MCP retirado: {n}" for n in retirados])
    privado = configuracion["proyectos"][etiqueta]["modo"] == "privado"
    if privado and versionados(proyecto, [MCP]):
        return [f"ATENCIÓN: {MCP} está versionado en un proyecto privado; sus servidores no se aplican"] \
            if elegidos or retirados else []
    quedan = {n: v for n, v in actuales.items() if n not in retirados} | elegidos
    if quedan == actuales:
        return []
    cambios = len(retirados) + sum(1 for n, v in elegidos.items() if actuales.get(n) != v)
    resto = {c: v for c, v in escrito.items() if c != "mcpServers"}
    if quedan or resto:
        escribir_json(ruta, {**resto, "mcpServers": quedan} if quedan else resto)
    else:
        disco().borrar(ruta)
    if privado and quedan:
        excluir_de_git(proyecto, [MCP])
    return [f"servidores MCP ({contar(cambios, 'cambio')})"]


def base_desfasada(configuracion: dict[str, Any], proyecto: Path) -> list[str]:
    """Copias de la base en un proyecto compartido que `apply` cambiaría."""
    contexto = configuracion["contexto"]
    fuera = {en_claude(r) for r in indice(contexto)}
    lineas = []
    for ruta in rutas_del_equipo(configuracion):
        cambios: dict[str, list[str]] = {}
        for origen, (rutas, ajenos) in por_origen(contexto, [ruta]).items():
            for tipo, lista in diferencias(origen, proyecto / ".claude", rutas, fuera | ajenos).items():
                cambios[tipo] = cambios.get(tipo, []) + lista
        # Los hooks propios del proyecto conviven con los de la base.
        if ruta == "hooks":
            cambios.pop("solo en el destino")
        lineas += [f"base {tipo.replace('origen', 'repositorio')}: .claude/{r}"
                   for tipo, lista in cambios.items() for r in lista]
    return lineas


def sincronizar_espejos(accion: str, configuracion: dict[str, Any]) -> bool:
    """Otros `~/.claude` de la máquina, como el de WSL; solo reciben la base."""
    contexto = configuracion["contexto"]
    grupos, quedan = por_origen(contexto, configuracion["global"]["rutas"]), False
    for espejo in (expandir(ruta) for ruta in configuracion["global"].get("espejos", [])):
        if not disco().existe(espejo):
            print(f"global en {espejo.as_posix()}: no existe; se omite.")
        elif accion == "status":
            lineas = [f"{tipo.replace('origen', 'repositorio')}: {r}" for origen, (rutas, ajenos) in grupos.items()
                      for tipo, lista in diferencias(origen, espejo, rutas, ajenos).items() for r in lista]
            lineas += linea_de_ajustes(configuracion, espejo)
            print(f"global en {espejo.as_posix()}: {contar(len(lineas), 'diferencia') if lineas else 'sin diferencias'}")
            for linea in lineas:
                print(f"  {linea}")
            quedan = quedan or bool(lineas)
        else:
            total = sum(espejar(origen, espejo, rutas, ajenos) for origen, (rutas, ajenos) in grupos.items())
            ajustes = "; ajustes actualizados" if ajustes_globales(configuracion, "apply", espejo) else ""
            print(f"global en {espejo.as_posix()}: {contar(total, 'archivo aplicado')}{ajustes}")
    return quedan


def ejecutar(accion: str, etiqueta: str, configuracion: dict[str, Any]) -> bool:
    """Devuelve True si `status` halló diferencias."""
    quedan = ejecutar_en_destino(accion, etiqueta, configuracion)
    # Lo editado se guarda desde el destino principal; un espejo no se lee.
    if etiqueta == "global" and accion != "save":
        quedan = sincronizar_espejos(accion, configuracion) or quedan
    return quedan


def ejecutar_en_destino(accion: str, etiqueta: str, configuracion: dict[str, Any]) -> bool:
    contexto = configuracion["contexto"]
    if etiqueta == "global":
        destino, fuera = home_global(configuracion), set()
        grupos = por_origen(contexto, configuracion["global"]["rutas"])
    else:
        entrada = configuracion["proyectos"][etiqueta]
        destino, guardado = expandir(entrada["destino"]), config.carpeta_del_proyecto(configuracion, etiqueta)
        grupos = {guardado: (RUTAS_DE_PROYECTO, set())}
    # Del destino global que falta no hay nada que guardar; `apply` lo crea.
    if not disco().existe(destino) and (etiqueta != "global" or accion == "save"):
        print(f"{etiqueta}: el destino {destino} no existe; se omite.")
        return False
    if etiqueta != "global":
        fuera = (base_para_proyecto(configuracion) | {".claude/settings.local.json", ELECCION}
                 | de_la_biblioteca(configuracion, destino))
        fuera |= {f".claude/{en_claude(r)}" for r in indice(contexto)}

    if accion == "status":
        cambios: dict[str, list[str]] = {}
        for origen, (rutas, ajenos) in grupos.items():
            for tipo, lista in diferencias(origen, destino, rutas, fuera | ajenos).items():
                cambios[tipo] = cambios.get(tipo, []) + lista
        lineas = [f"{tipo.replace('origen', 'repositorio')}: {r}" for tipo, lista in cambios.items() for r in lista]
        if etiqueta == "global":
            lineas += linea_de_ajustes(configuracion, destino)
        else:
            lineas += sincronizar_biblioteca(configuracion, etiqueta, destino, "status")
            lineas += sincronizar_mcp(configuracion, etiqueta, destino, "status")
        if etiqueta != "global" and configuracion["proyectos"][etiqueta]["modo"] == "compartido":
            lineas += base_desfasada(configuracion, destino)
        total = len(lineas)
        modo = "" if etiqueta == "global" else f" ({configuracion['proyectos'][etiqueta]['modo']})"
        print(f"{etiqueta}{modo}: {'sin diferencias' if not total else contar(total, 'diferencia')}")
        for linea in lineas:
            print(f"  {linea}")
        if etiqueta != "global" and configuracion["proyectos"][etiqueta]["modo"] == "privado":
            for archivo in versionados(destino, RUTAS_DE_PROYECTO):
                print(f"  ATENCIÓN: versionado en un proyecto privado: {archivo}")
        if etiqueta != "global" and configuracion["proyectos"][etiqueta]["modo"] == "compartido":
            for ruta in ignorados_del_compartido(destino):
                print(f"  ATENCIÓN: ignorado por git en un proyecto compartido: {ruta}")
        return total > 0

    total = sum(espejar(*((destino, origen) if accion == "save" else (origen, destino)), rutas, fuera | ajenos)
                for origen, (rutas, ajenos) in grupos.items())
    extra = []
    if etiqueta == "global" and ajustes_globales(configuracion, accion):
        extra.append("ajustes actualizados")
    if etiqueta != "global":
        extra += sincronizar_biblioteca(configuracion, etiqueta, destino, accion)
        # Antes del bloqueo nuevo, que olvida los servidores ya retirados.
        extra += sincronizar_mcp(configuracion, etiqueta, destino, accion)
    if etiqueta != "global" and accion == "apply":
        escribir_eleccion(configuracion, etiqueta, destino)
        escribir_bloqueo(configuracion, etiqueta)
        if escribir_puntero_local(destino, etiqueta, guardado.parent.parent):
            extra.append(f"{PUNTERO_LOCAL} actualizado")
        if configuracion["proyectos"][etiqueta]["modo"] == "compartido":
            extra.append(f"base copiada ({contar(copiar_base(configuracion, destino), 'cambio')})")
            # Los hooks y plugins de la base viven también en la versión guardada.
            ajustes = destino / ".claude" / "settings.json"
            if disco().existe(ajustes):
                disco().copiar(ajustes, guardado / ".claude" / "settings.json")
            excluir_de_git(destino, LOCALES_DEL_COMPARTIDO)
            versionadas = incluir_en_git(destino, [r for r in EXCLUIDAS_DE_GIT if r != PUNTERO_LOCAL])
            extra += [f"vuelve a git: {', '.join(versionadas)}"] if versionadas else []
        else:
            quitadas = quitar_base(configuracion, destino)
            # La versión guardada sigue a los ajustes que quedan sin la base.
            ajustes, guardados = destino / ".claude" / "settings.json", guardado / ".claude" / "settings.json"
            if disco().existe(ajustes):
                disco().copiar(ajustes, guardados)
            elif disco().existe(guardados):
                disco().borrar(guardados)
            nuevas = excluir_de_git(destino, EXCLUIDAS_DE_GIT)
            extra += [f"copias de la base quitadas: {quitadas}"] if quitadas else []
            extra += [f"excluido de git: {', '.join(nuevas)}"] if nuevas else []
    hecho = "archivo guardado" if accion == "save" else "archivo aplicado"
    print(f"{etiqueta}: {contar(total, hecho)}" + (f"; {'; '.join(extra)}" if extra else ""))
    return False


def base_de(contexto: config.Contexto, rutas: list[str]) -> dict[str, Path]:
    """Cada archivo de la base por su ruta, desde la capa que lo trae."""
    return {r: origen / r for origen, (de_la_capa, ajenos) in por_origen(contexto, rutas).items()
            for r in archivos(origen, de_la_capa, ajenos)}


def revisiones(configuracion: dict[str, Any]) -> list[validador_claude.Revision]:
    """Lo que cada pack de la organización revisa además en una regla."""
    return paquetes.funciones(configuracion.get("paquetes", []), "revisar_regla")


def base_de_la_maquina(configuracion: dict[str, Any]) -> dict[str, Path]:
    """La base de todas las organizaciones cargadas, que reúne la carpeta global."""
    reunida = configuracion.get("base_de_la_maquina")
    if reunida is None:
        return base_de(configuracion["contexto"], configuracion["global"]["rutas"])
    return base_de(reunida["contexto"], reunida["rutas"])


def imprimir_informe(informe: validador_claude.Informe) -> None:
    for linea in informe.lineas():
        print(f"  {linea}")


def validar_base(configuracion: dict[str, Any]) -> bool:
    """La base y la biblioteca de la organización, desde sus capas; vale en la CI."""
    contexto = configuracion["contexto"]
    informe = validador_claude.validar_base(
        base_de(contexto, configuracion["global"]["rutas"]),
        {en_claude(clave): archivo for clave, archivo in indice(contexto).items()},
        ajustes=capa_de_la_clave(contexto, "hooks"), marca=MARCA_HOME,
        revisiones=revisiones(configuracion), home=home_global(configuracion),
        base_de_la_maquina=base_de_la_maquina(configuracion))
    imprimir_informe(informe)
    return bool(informe.errores)


def validar(configuracion: dict[str, Any], etiqueta: str) -> bool:
    """El proyecto contra la base de su organización, con el costo de sus `muestras`."""
    entrada, contexto = configuracion["proyectos"][etiqueta], configuracion["contexto"]
    informe = validador_claude.validar_proyecto(
        expandir(entrada["destino"]), base_de(contexto, configuracion["global"]["rutas"]),
        home=home_global(configuracion), compartido=entrada["modo"] == "compartido", central=contexto.raiz.name,
        muestras=entrada.get("muestras", []), revisiones=revisiones(configuracion),
        base_de_la_maquina=base_de_la_maquina(configuracion))
    informe.previos = len(configuracion.get("errores_de_configuracion", []))
    imprimir_informe(informe)
    return bool(informe.errores)


def probar(configuracion: dict[str, Any], etiqueta: str, opciones: list[str]) -> bool:
    """Casos de la base, del proyecto y de su elección en la biblioteca, con el
    probador que trae la base de su organización."""
    destino = expandir(configuracion["proyectos"][etiqueta]["destino"])
    script = configuracion["contexto"].ubicar("global", PROBADOR) / PROBADOR
    if not disco().existe(script):
        raise DevkitError(f"{etiqueta}: ningún pack de su organización trae el probador de casos ({PROBADOR}) "
                          "ni está en global/ del repositorio de configuración, así que `test` no tiene con qué correr. "
                          "`check` valida sin él.")
    casos = casos_de_la_biblioteca(configuracion, etiqueta)
    if not (casos or script.with_name("rule-cases.json").exists() or (destino / ".claude/rule-cases.json").exists()):
        raise DevkitError(f"{etiqueta}: ningún caso de comportamiento para probar; la base, la biblioteca "
                          "elegida y el proyecto no traen ninguno.")
    if shutil.which("claude") is None:
        raise DevkitError("test abre sesiones de Claude Code y necesita `claude` en el PATH.")
    with tempfile.TemporaryDirectory() as carpeta:
        extra = Path(carpeta) / "biblioteca.json"
        extra.write_text(json.dumps(casos, ensure_ascii=False), encoding="utf-8")
        salida = subprocess.run([sys.executable, str(script), str(destino), "--casos", str(extra), *opciones],
                                check=False)
    if salida.returncode == 2:
        raise DevkitError(f"{etiqueta}: el probador no pudo correr los casos; su mensaje dice por qué.")
    return salida.returncode != 0
