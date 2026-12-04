"""Adaptador de Claude Code: `~/.claude`, `CLAUDE.md` y `.claude/` de cada proyecto.

Modos de proyecto (`devkit.json`):
    privado     fuera del git del proyecto (`.git/info/exclude`); la base
                global actúa desde `~/.claude`.
    compartido  versionado en el git del proyecto para el equipo, con copia
                literal de la base global y sus hooks registrados.
"""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from abitech_devkit import config
from abitech_devkit.biblioteca import (casos_de_la_biblioteca, de_la_pieza, escribir_bloqueo, eleccion, huella, indice,
                               piezas_de, revisar, ruta_del_bloqueo)
from abitech_devkit.config import escribir_json, expandir, leer_json
from abitech_devkit.fs import IGNORADOS, archivos, diferencias, espejar, mismo_contenido
from abitech_devkit.git import es_de_wsl, excluir_de_git, ignorados, partes_de_wsl, ruta_en_wsl, versionados

# Carpeta de la biblioteca → su lugar en `.claude/` del proyecto.
DESTINOS_DE_LA_BIBLIOTECA = {"tech": "rules/tech", "practices": "rules/practices", "skills": "skills"}
RUTAS_DE_PROYECTO = ["CLAUDE.md", ".claude"]
# Se genera en cada `restaurar` desde la elección; no se guarda.
ELECCION = ".claude/rules/project/choices.md"
EXCLUIDAS_DE_GIT = ["CLAUDE.md", "CLAUDE.local.md", ".claude/"]
# Ajustes de la base que un proyecto compartido lleva para su equipo.
AJUSTES_DE_LA_BASE = ("enabledPlugins", "extraKnownMarketplaces")
# La carpeta personal cambia por máquina; se guarda con esta marca.
MARCA_HOME = "{CLAUDE_HOME}"
# Claude Code lo carga y nadie lo versiona: ahí va lo que es de esta máquina.
PUNTERO_LOCAL = "CLAUDE.local.md"
INICIO_DEL_PUNTERO, FIN_DEL_PUNTERO = "<!-- devkit:inicio -->", "<!-- devkit:fin -->"
# Lo propio de Claude Code vive en agents/claude/; el resto de la base, en global/.
PROPIAS_DE_CLAUDE = ("agents", "settings.json")


def en_claude(clave: str) -> str:
    """La ruta en `.claude/` de una clave de la biblioteca (`tech/x.md`)."""
    carpeta, resto = clave.split("/", 1)
    return f"{DESTINOS_DE_LA_BIBLIOTECA[carpeta]}/{resto}"


def ruta_nueva_en_la_biblioteca(relativa: str) -> Path:
    """Dónde guardar lo que aún no existe; una regla nueva queda sin familia."""
    for carpeta, destino in DESTINOS_DE_LA_BIBLIOTECA.items():
        if relativa.startswith(f"{destino}/"):
            return config.BIBLIOTECA / carpeta / relativa.removeprefix(f"{destino}/")
    raise ValueError(f"{relativa} no es una ruta de la biblioteca")


def base_propia() -> Path:
    return config.AGENTES / "claude"


def origen_de(ruta: str) -> Path:
    return base_propia() if ruta in PROPIAS_DE_CLAUDE else config.GLOBAL


def por_origen(rutas: list[str]) -> dict[Path, list[str]]:
    """Las rutas de la base agrupadas por la carpeta del repositorio que las guarda."""
    grupos: dict[Path, list[str]] = {}
    for ruta in rutas:
        grupos.setdefault(origen_de(ruta), []).append(ruta)
    return grupos


def home_global(configuracion: dict) -> Path:
    return expandir(configuracion["global"]["destino"])


def ruta_para_hooks(destino: Path) -> str:
    """La carpeta del destino como la ve quien corre sus hooks."""
    return partes_de_wsl(destino)[1] if es_de_wsl(destino) else destino.as_posix()


def ajustes_globales(configuracion: dict, sentido: str, destino: Path | None = None) -> bool:
    """Solo las claves administradas de `settings.json` (permisos, hooks)."""
    entrada, destino = configuracion["global"], destino or home_global(configuracion)
    claves, home = entrada.get("claves_de_ajustes", []), ruta_para_hooks(destino)
    guardados_ruta, vivos_ruta = base_propia() / "settings.json", destino / "settings.json"
    vivos, guardados = leer_json(vivos_ruta), leer_json(guardados_ruta)
    if sentido == "guardar":
        nuevo = json.loads(json.dumps({c: vivos[c] for c in claves if c in vivos}).replace(home, MARCA_HOME))
        if nuevo != guardados:
            escribir_json(guardados_ruta, nuevo)
            return True
        return False
    nuevo = json.loads(json.dumps(guardados).replace(MARCA_HOME, home))
    if all(vivos.get(c) == nuevo.get(c) for c in claves):
        return False
    for clave in claves:
        if clave in nuevo:
            vivos[clave] = nuevo[clave]
        else:
            vivos.pop(clave, None)
    escribir_json(vivos_ruta, vivos)
    return True


def base_para_proyecto(configuracion: dict) -> set[str]:
    """Archivos de la base global que un proyecto compartido lleva copiados."""
    return {f".claude/{r}" for origen, rutas in por_origen(configuracion["global"]["rutas"]).items()
            for r in archivos(origen, rutas)}


def copiar_base(configuracion: dict, proyecto: Path) -> int:
    """Modo compartido: copia literal de la base y hooks con ruta del proyecto."""
    cambios = 0
    rutas_globales = configuracion["global"]["rutas"]
    # `rules/tech/` reúne la base y la biblioteca; el espejo no toca la biblioteca.
    de_la_biblioteca_en_claude = {en_claude(r) for r in indice()}
    for ruta in rutas_globales:
        if ruta == "hooks":
            for script in archivos(config.GLOBAL, ["hooks"]):
                copia = proyecto / ".claude" / script
                if not copia.exists() or not mismo_contenido(config.GLOBAL / script, copia):
                    copia.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(config.GLOBAL / script, copia)
                    cambios += 1
        elif (origen_de(ruta) / ruta).exists():
            cambios += espejar(origen_de(ruta), proyecto / ".claude", [ruta], de_la_biblioteca_en_claude)
    base = json.loads(json.dumps(leer_json(base_propia() / "settings.json"))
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
    exclusiones = [f"**{home}/rules/{r.split('/', 1)[1]}/**" for r in rutas_globales if r.startswith("rules/")]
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
        f"{devkit} pull {etiqueta}",
        "```",
        "",
        f"`{devkit} apply {etiqueta}` trae la versión guardada",
        "y pisa lo editado sin guardar.",
        FIN_DEL_PUNTERO,
    ])
    ruta = proyecto / PUNTERO_LOCAL
    actual = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
    if INICIO_DEL_PUNTERO in actual and FIN_DEL_PUNTERO in actual:
        antes, resto = actual.split(INICIO_DEL_PUNTERO, 1)
        nuevo = antes + bloque + resto.split(FIN_DEL_PUNTERO, 1)[1]
    else:
        nuevo = (actual.rstrip("\n") + "\n\n" if actual.strip() else "") + bloque + "\n"
    if nuevo == actual:
        return False
    ruta.write_text(nuevo, encoding="utf-8", newline="\n")
    return True


def ignorados_del_compartido(proyecto: Path) -> list[str]:
    """Lo que un proyecto compartido debe versionar y su `.gitignore` tapa."""
    deben = archivos(proyecto, RUTAS_DE_PROYECTO, {".claude/settings.local.json"})
    fuera = ignorados(proyecto, sorted(deben))
    # Una carpeta entera tapada se nombra una vez.
    return sorted({"/".join(ruta.split("/")[:2]) for ruta in fuera})


def sin_hooks_de_la_base(hooks: dict) -> dict:
    """Los hooks propios del proyecto, sin los que llaman a un script de la base."""
    scripts = {Path(r).name for r in archivos(config.GLOBAL, ["hooks"])}

    def es_de_la_base(hook: dict) -> bool:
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
        restos = [r for r in carpeta.iterdir() if r.name not in IGNORADOS]
        if restos:
            return
        shutil.rmtree(carpeta)
        carpeta = carpeta.parent


def quitar_base(configuracion: dict, proyecto: Path) -> int:
    """Modo privado: sin copias de la base; actúa la global."""
    cambios = 0
    for relativa in base_para_proyecto(configuracion):
        copia = proyecto / relativa
        if copia.exists():
            copia.unlink()
            cambios += 1
            quitar_carpetas_vacias(copia.parent, proyecto / ".claude")
    for nombre, claves in (("settings.json", ("hooks", *AJUSTES_DE_LA_BASE)),
                           ("settings.local.json", ("claudeMdExcludes",))):
        ruta = proyecto / ".claude" / nombre
        ajustes = leer_json(ruta)
        antes = json.dumps(ajustes, sort_keys=True)
        for clave in claves:
            if clave == "hooks" and ajustes.get("hooks"):
                ajustes["hooks"] = sin_hooks_de_la_base(ajustes["hooks"])
                if not ajustes["hooks"]:
                    ajustes.pop("hooks")
            else:
                ajustes.pop(clave, None)
        if json.dumps(ajustes, sort_keys=True) != antes:
            escribir_json(ruta, ajustes) if ajustes else ruta.unlink()
            cambios += 1
    return cambios


def escribir_eleccion(configuracion: dict, etiqueta: str, proyecto: Path) -> None:
    """Las prácticas elegidas, visibles para la IA en toda sesión.

    Las reglas, skills y perfiles no se listan: lo suyo carga solo al tocar sus
    archivos, y listarlo costaría en cada sesión.
    """
    ruta = proyecto / ELECCION
    practicas = eleccion(configuracion, etiqueta)["practicas"]
    if not practicas:
        if ruta.exists():
            ruta.unlink()
        return
    lineas = ["# Elección del proyecto", "",
              "Generado desde la configuración central de la organización; no se edita aquí.", "",
              f"- Prácticas: {', '.join(practicas)}", ""]
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(lineas), encoding="utf-8", newline="\n")


def de_la_biblioteca(configuracion: dict, proyecto: Path) -> set[str]:
    """Archivos del proyecto que son copia de la biblioteca o deberían serlo."""
    tecnicas = archivos(proyecto, [".claude/rules/tech", ".claude/rules/practices"]) - base_para_proyecto(configuracion)
    skills = {f".claude/{en_claude(r)}" for r in indice() if r.startswith("skills/")}
    return tecnicas | {r for r in archivos(proyecto, [".claude/skills"]) if r in skills}


def sincronizar_biblioteca(configuracion: dict, etiqueta: str, proyecto: Path, accion: str) -> list[str]:
    """Estado, guardado o copia de la parte de la biblioteca de un proyecto."""
    elegidas = piezas_de(configuracion, etiqueta)
    # Cada pieza elegida con su ruta en `.claude/`; las comparaciones van en rutas.
    piezas = {en_claude(e): e for e in elegidas}
    claude = proyecto / ".claude"
    elegidos = de_la_pieza(indice(), elegidas)
    en_destino = {en_claude(clave): archivo for clave, archivo in elegidos.items()}
    en_proyecto = archivos(claude, list(piezas))
    cambios = {"solo en la biblioteca": sorted(set(en_destino) - en_proyecto),
               "solo en el proyecto": sorted(en_proyecto - set(en_destino)),
               "distintos": [r for r in sorted(set(en_destino) & en_proyecto)
                             if not mismo_contenido(en_destino[r], claude / r)]}

    def elegida(relativa: str) -> bool:
        return any(relativa == r or relativa.startswith(f"{r}/") for r in piezas)

    if accion == "estado":
        sobrantes = sorted(r.removeprefix(".claude/") for r in de_la_biblioteca(configuracion, proyecto)
                           if not elegida(r.removeprefix(".claude/")))
        adoptado = leer_json(ruta_del_bloqueo(configuracion, etiqueta)).get("biblioteca", {})
        lineas = []
        for tipo, lista in cambios.items():
            for relativa in lista:
                pieza = next((p for r, p in piezas.items() if relativa == r or relativa.startswith(f"{r}/")), relativa)
                if tipo == "distintos" and pieza in adoptado:
                    actual = huella(list(de_la_pieza(elegidos, [pieza]).values()))
                    tipo = "biblioteca más nueva que lo adoptado" if actual != adoptado[pieza] else "editada en el proyecto"
                lineas.append(f"{tipo}: {relativa}")
        return lineas + [f"no elegido por el proyecto: {r}" for r in sobrantes]
    if accion == "guardar":
        # Lo que falta en el proyecto sigue en la biblioteca, que es de todos.
        adoptado = leer_json(ruta_del_bloqueo(configuracion, etiqueta)).get("biblioteca", {})

        def adoptada(relativa: str) -> bool:
            return any(p in adoptado for r, p in piezas.items() if relativa == r or relativa.startswith(f"{r}/"))

        # Sin adopción previa, lo distinto es una copia antigua y no una edición.
        antiguas = [r for r in cambios["distintos"] if not adoptada(r)]
        nuevos = cambios["solo en el proyecto"] + [r for r in cambios["distintos"] if r not in antiguas]
        for relativa in nuevos:
            destino = en_destino.get(relativa) or ruta_nueva_en_la_biblioteca(relativa)
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(claude / relativa, destino)
        mensajes = [f"biblioteca: {len(nuevos)} archivos guardados"] if nuevos else []
        return mensajes + [f"ATENCIÓN: {r} difiere de la biblioteca sin haberla adoptado; no se guarda"
                           for r in antiguas]
    for relativa in cambios["solo en el proyecto"]:
        (claude / relativa).unlink()
    for relativa in cambios["solo en la biblioteca"] + cambios["distintos"]:
        (claude / relativa).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(en_destino[relativa], claude / relativa)
    total = sum(len(lista) for lista in cambios.values())
    for vacia in sorted((d for r in piezas if (claude / r).is_dir() for d in (claude / r).rglob("*")), reverse=True):
        if vacia.is_dir() and not any(vacia.iterdir()):
            vacia.rmdir()
    for relativa in de_la_biblioteca(configuracion, proyecto):
        if not elegida(relativa.removeprefix(".claude/")):
            retirado = proyecto / relativa
            retirado.unlink()
            total += 1
            if not any(retirado.parent.iterdir()):
                retirado.parent.rmdir()
    return [f"biblioteca copiada ({total} cambios)"] if total else []


def base_desfasada(configuracion: dict, proyecto: Path) -> list[str]:
    """Copias de la base en un proyecto compartido que `restaurar` cambiaría."""
    fuera = {en_claude(r) for r in indice()}
    lineas = []
    for ruta in configuracion["global"]["rutas"]:
        cambios = diferencias(origen_de(ruta), proyecto / ".claude", [ruta], fuera)
        # Los hooks propios del proyecto conviven con los de la base.
        if ruta == "hooks":
            cambios.pop("solo en el destino")
        lineas += [f"base {tipo.replace('origen', 'repositorio')}: .claude/{r}"
                   for tipo, lista in cambios.items() for r in lista]
    return lineas


def sincronizar_espejos(accion: str, configuracion: dict) -> bool:
    """Otros `~/.claude` de la máquina, como el de WSL; solo reciben la base."""
    grupos, quedan = por_origen(configuracion["global"]["rutas"]), False
    for espejo in (expandir(ruta) for ruta in configuracion["global"].get("espejos", [])):
        if not espejo.exists():
            print(f"global en {espejo.as_posix()}: no existe; se omite.")
        elif accion == "estado":
            lineas = [f"{tipo.replace('origen', 'repositorio')}: {r}" for origen, rutas in grupos.items()
                      for tipo, lista in diferencias(origen, espejo, rutas).items() for r in lista]
            print(f"global en {espejo.as_posix()}: {f'{len(lineas)} diferencias' if lineas else 'sin diferencias'}")
            for linea in lineas:
                print(f"  {linea}")
            quedan = quedan or bool(lineas)
        else:
            total = sum(espejar(origen, espejo, rutas) for origen, rutas in grupos.items())
            ajustes = "; ajustes actualizados" if ajustes_globales(configuracion, "restaurar", espejo) else ""
            print(f"global en {espejo.as_posix()}: {total} archivos restaurados{ajustes}")
    return quedan


def ejecutar(accion: str, etiqueta: str, configuracion: dict) -> bool:
    """Devuelve True si quedan diferencias (solo para `estado`)."""
    quedan = ejecutar_en_destino(accion, etiqueta, configuracion)
    # Lo editado se guarda desde el destino principal; un espejo no se lee.
    if etiqueta == "global" and accion != "guardar":
        quedan = sincronizar_espejos(accion, configuracion) or quedan
    return quedan


def ejecutar_en_destino(accion: str, etiqueta: str, configuracion: dict) -> bool:
    if etiqueta == "global":
        destino, fuera = home_global(configuracion), set()
        grupos = por_origen(configuracion["global"]["rutas"])
    else:
        entrada = configuracion["projects"][etiqueta]
        destino, guardado = expandir(entrada["destino"]), config.carpeta_del_proyecto(configuracion, etiqueta)
        grupos = {guardado: RUTAS_DE_PROYECTO}
    if not destino.exists():
        print(f"{etiqueta}: el destino {destino} no existe; se omite.")
        return False
    if etiqueta != "global":
        fuera = (base_para_proyecto(configuracion) | {".claude/settings.local.json", ELECCION}
                 | de_la_biblioteca(configuracion, destino))
        fuera |= {f".claude/{en_claude(r)}" for r in indice()}

    if accion == "estado":
        cambios: dict[str, list[str]] = {}
        for origen, rutas in grupos.items():
            for tipo, lista in diferencias(origen, destino, rutas, fuera).items():
                cambios[tipo] = cambios.get(tipo, []) + lista
        lineas = [f"{tipo.replace('origen', 'repositorio')}: {r}" for tipo, lista in cambios.items() for r in lista]
        if etiqueta != "global":
            lineas += sincronizar_biblioteca(configuracion, etiqueta, destino, "estado")
        if etiqueta != "global" and configuracion["projects"][etiqueta]["modo"] == "compartido":
            lineas += base_desfasada(configuracion, destino)
        total = len(lineas)
        modo = "" if etiqueta == "global" else f" ({configuracion['projects'][etiqueta]['modo']})"
        print(f"{etiqueta}{modo}: {'sin diferencias' if not total else f'{total} diferencias'}")
        for linea in lineas:
            print(f"  {linea}")
        if etiqueta != "global" and configuracion["projects"][etiqueta]["modo"] == "privado":
            for archivo in versionados(destino, RUTAS_DE_PROYECTO):
                print(f"  ATENCIÓN: versionado en un proyecto privado: {archivo}")
        if etiqueta != "global" and configuracion["projects"][etiqueta]["modo"] == "compartido":
            for ruta in ignorados_del_compartido(destino):
                print(f"  ATENCIÓN: ignorado por git en un proyecto compartido: {ruta}")
        return total > 0

    total = sum(espejar(*((destino, origen) if accion == "guardar" else (origen, destino)), rutas, fuera)
                for origen, rutas in grupos.items())
    extra = []
    if etiqueta == "global" and ajustes_globales(configuracion, accion):
        extra.append("ajustes actualizados")
    if etiqueta != "global":
        extra += sincronizar_biblioteca(configuracion, etiqueta, destino, accion)
    if etiqueta != "global" and accion == "restaurar":
        escribir_eleccion(configuracion, etiqueta, destino)
        escribir_bloqueo(configuracion, etiqueta)
        if escribir_puntero_local(destino, etiqueta, guardado.parent.parent):
            extra.append(f"{PUNTERO_LOCAL} actualizado")
        if configuracion["projects"][etiqueta]["modo"] == "compartido":
            extra.append(f"base copiada ({copiar_base(configuracion, destino)} cambios)")
            # Los hooks y plugins de la base viven también en la versión guardada.
            ajustes = destino / ".claude" / "settings.json"
            if ajustes.exists():
                (guardado / ".claude").mkdir(parents=True, exist_ok=True)
                shutil.copy2(ajustes, guardado / ".claude" / "settings.json")
            excluir_de_git(destino, [PUNTERO_LOCAL])
        else:
            quitadas = quitar_base(configuracion, destino)
            # La versión guardada sigue a los ajustes que quedan sin la base.
            ajustes, guardados = destino / ".claude" / "settings.json", guardado / ".claude" / "settings.json"
            if ajustes.exists():
                guardados.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ajustes, guardados)
            elif guardados.exists():
                guardados.unlink()
            nuevas = excluir_de_git(destino, EXCLUIDAS_DE_GIT)
            extra += [f"copias de la base quitadas: {quitadas}"] if quitadas else []
            extra += [f"excluido de git: {', '.join(nuevas)}"] if nuevas else []
    verbo = "guardados" if accion == "guardar" else "restaurados"
    print(f"{etiqueta}: {total} archivos {verbo}" + (f"; {'; '.join(extra)}" if extra else ""))
    return False


def validar(configuracion: dict, etiqueta: str) -> bool:
    """Corre el validador en el proyecto con el costo de sus `muestras`."""
    entrada = configuracion["projects"][etiqueta]
    destino = expandir(entrada["destino"])
    validador = home_global(configuracion) / "skills/configuring-ai-setup/scripts/validate.py"
    comando = [sys.executable, str(validador), str(destino), "--tope", str(config.TOPE_DE_TOKENS)]
    if entrada.get("muestras"):
        comando += ["--costo", *entrada["muestras"]]
    salida = subprocess.run(comando, capture_output=True, text=True, encoding="utf-8")
    lineas = [l for l in salida.stdout.splitlines() if l.strip() and not l.startswith("     ")]
    configuracion_mal = [e.split(": ", 1)[1] for e in revisar(configuracion) if e.startswith(f"{etiqueta}: ")]
    print(f"{etiqueta}:")
    for linea in [f"ERROR  {e}" for e in configuracion_mal] + lineas:
        print(f"  {linea.strip()}")
    return salida.returncode != 0 or bool(configuracion_mal)


def probar(configuracion: dict, etiqueta: str, opciones: list[str]) -> bool:
    """Casos de la base, del proyecto y de su elección en la biblioteca."""
    destino = expandir(configuracion["projects"][etiqueta]["destino"])
    script = home_global(configuracion) / "skills/configuring-ai-setup/scripts/check_rule_behavior.py"
    with tempfile.TemporaryDirectory() as carpeta:
        casos = Path(carpeta) / "biblioteca.json"
        casos.write_text(json.dumps(casos_de_la_biblioteca(configuracion, etiqueta), ensure_ascii=False),
                         encoding="utf-8")
        salida = subprocess.run([sys.executable, str(script), str(destino), "--casos", str(casos), *opciones])
    return salida.returncode != 0
