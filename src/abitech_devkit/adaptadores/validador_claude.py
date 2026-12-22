"""Valida reglas, skills, `CLAUDE.md` y hooks como los carga Claude Code.

Los límites son los de code.claude.com/docs/en/memory y /skills. La base se
lee de las capas de la organización; de la carpeta global de la máquina, las
reglas personales, las de la base editadas allí y lo que cuesta cargarla.
"""

import os
import re
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any

from abitech_devkit.errores import DevkitError, datos_de_json
from abitech_devkit.fs import leer_texto
from abitech_devkit.texto import contar

# Pasado el límite oficial baja la adherencia y Claude Code avisa.
MAX_LINEAS_REGLA = 200
MAX_LINEAS_CLAUDE_MD = 200
MAX_LINEAS_SKILL = 500
MAX_DESCRIPCION_SKILL = 1024
MAX_NOMBRE_SKILL = 64
# Medido con el uso que informa `claude -p` sobre las reglas del pack.
BYTES_POR_TOKEN = 2.25
# Lo que cargan las reglas al tocar una muestra. Pasado este peso ocupan
# más del 15 % de una ventana de 200 mil.
TOPE_DE_TOKENS = 31_000
IGNORADOS = {".git", "node_modules", "vendor", "storage", "dist", "build", ".next"}
ARCHIVOS_CONOCIDOS = {"CLAUDE.md", "CLAUDE.local.md", "SKILL.md", "AGENTS.md", "README.md", "MEMORY.md",
                      "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", "LICENSE.md"}
# Lo que solo existe en la máquina de quien configura el proyecto.
FUERA_DEL_REPOSITORIO = (r"[A-Za-z]:[/\\][\w.-]|//wsl|~/\.claude"
                         r"|\bdevkit (status|plan|apply|save|check|test)\b")
EXTENSIONES_DE_SCRIPT = (".py", ".php", ".js", ".sh", ".ps1")
VARIABLE_DEL_PROYECTO = "${CLAUDE_PROJECT_DIR}"

# Un pack recibe la ruta de la regla como en la base y su texto.
Revision = Callable[[str, str], list[str]]
# Las prácticas elegidas, que la IA ve en toda sesión; la escribe apply.
ELECCION = "rules/project/choices.md"


@dataclass
class Informe:
    errores: list[str] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)
    costos: list[str] = field(default_factory=list)
    # Los errores que `check` imprimió antes, que el resumen también cuenta.
    previos: int = 0

    def lineas(self) -> list[str]:
        """Lo que imprime `check`, con los avisos primero."""
        total = contar(len(self.errores) + self.previos, "error")
        return ([f"AVISO  {a}" for a in self.avisos] + [f"ERROR  {e}" for e in self.errores]
                + [f"{total}, {contar(len(self.avisos), 'aviso')}"] + self.costos)


def expandir_llaves(patron: str) -> list[str]:
    hallado = re.search(r"\{([^{}]*)\}", patron)
    if not hallado:
        return [patron]
    return [expandida for opcion in hallado.group(1).split(",")
            for expandida in expandir_llaves(patron[: hallado.start()] + opcion + patron[hallado.end():])]


@cache
def glob_a_regex(patron: str) -> re.Pattern[str]:
    i, salida = 0, ""
    while i < len(patron):
        if patron.startswith("**/", i):
            salida, i = salida + r"(?:.*/)?", i + 3
        elif patron.startswith("**", i):
            salida, i = salida + r".*", i + 2
        elif patron[i] == "*":
            salida, i = salida + r"[^/]*", i + 1
        elif patron[i] == "?":
            salida, i = salida + r"[^/]", i + 1
        else:
            salida, i = salida + re.escape(patron[i]), i + 1
    return re.compile(salida + r"\Z")


def coincide(patron: str, ruta: str) -> bool:
    return any(glob_a_regex(p).match(ruta) for p in expandir_llaves(patron))


def leer_frontmatter(texto: str) -> tuple[dict[str, Any] | None, str]:
    """Los campos y el cuerpo; sin frontmatter, los campos son None."""
    if not texto.startswith("---"):
        return None, texto
    fin = texto.find("\n---", 3)
    if fin == -1:
        return {"__roto__": True}, texto
    bloque, cuerpo = texto[3:fin], texto[fin + 4:]
    campos: dict[str, Any] = {}
    clave = None
    for linea in bloque.splitlines():
        if not linea.strip() or linea.lstrip().startswith("#"):
            continue
        lista = re.match(r"\s+-\s*(.+)", linea)
        if lista and clave and isinstance(campos.get(clave), list):
            campos[clave].append(lista.group(1).strip().strip("'\""))
            continue
        if linea[0].isspace() and clave:
            # Escalar en bloque (`>-`, `|`) o mapa anidado (`metadata:`).
            if isinstance(campos[clave], str):
                campos[clave] = (campos[clave] + " " + linea.strip()).strip()
            elif campos[clave] == []:
                campos[clave] = {}
            continue
        par = re.match(r"([A-Za-z_-]+):\s*(.*)", linea)
        if not par:
            campos["__roto__"] = True
            continue
        clave, valor = par.group(1), par.group(2).strip()
        if valor in (">", ">-", ">+", "|", "|-", "|+"):
            campos[clave] = ""
        else:
            campos[clave] = valor.strip("'\"") if valor else []
    return campos, cuerpo


def patrones_de(campos: dict[str, Any] | None) -> list[str]:
    if not campos or "paths" not in campos:
        return []
    valor = campos["paths"]
    if isinstance(valor, str):
        return [p.strip().strip("'\"") for p in valor.split(",") if p.strip()]
    return [str(p) for p in valor] if isinstance(valor, list) else []


def archivos_del_proyecto(raiz: Path) -> list[str]:
    # Poda antes de bajar; el `node_modules` de pnpm puede traer enlaces rotos.
    rutas = []
    for carpeta, subcarpetas, nombres in os.walk(raiz):
        subcarpetas[:] = sorted(s for s in subcarpetas if s not in IGNORADOS)
        base = Path(carpeta).relative_to(raiz)
        rutas += [(base / n).as_posix() for n in sorted(nombres)]
    return rutas


def de_la_carpeta(carpeta: Path) -> dict[str, Path]:
    """Cada archivo bajo `carpeta` por su ruta relativa."""
    if not carpeta.is_dir():
        return {}
    return {r.relative_to(carpeta).as_posix(): r for r in sorted(carpeta.rglob("*"))
            if r.is_file() and "__pycache__" not in r.parts}


def reglas(archivos: dict[str, Path]) -> dict[str, Path]:
    return {r: a for r, a in archivos.items() if r.startswith("rules/") and r.endswith(".md")}


def skills(archivos: dict[str, Path]) -> dict[str, Path]:
    return {r: a for r, a in archivos.items() if re.fullmatch(r"skills/[^/]+/SKILL\.md", r)}


def leer_json_de_claude(ruta: Path, informe: Informe) -> dict[str, Any]:
    if not ruta.is_file():
        return {}
    try:
        datos = datos_de_json(leer_texto(ruta), ruta)
    except DevkitError as error:
        informe.errores.append(str(error))
        return {}
    return datos if isinstance(datos, dict) else {}


def validar_regla(informe: Informe, archivo: Path, relativa: str, archivos: list[str] | None,
                  revisiones: Sequence[Revision], de_la_base: bool) -> None:
    """Una regla de la base o de la biblioteca no se compara con archivos."""
    texto, nombre = leer_texto(archivo), archivo.as_posix()
    lineas = texto.count("\n") + 1
    if lineas > MAX_LINEAS_REGLA:
        informe.errores.append(f"{nombre}: {lineas} líneas (máximo {MAX_LINEAS_REGLA}); partir por tema o recortar")
    campos, cuerpo = leer_frontmatter(texto)
    if campos and campos.get("__roto__"):
        informe.errores.append(f"{nombre}: frontmatter que no parsea; se cargaría sin paths")
    for clave in campos or {}:
        if clave not in ("paths", "__roto__"):
            informe.avisos.append(f"{nombre}: campo «{clave}» ignorado; en una regla solo se lee paths")
    patrones = patrones_de(campos)
    # Sin paths solo van core/ de la base y la elección, que cargan al abrir.
    abre_la_sesion = (de_la_base and relativa.startswith("rules/core/")) or relativa == ELECCION
    if not patrones and not abre_la_sesion:
        informe.avisos.append(f"{nombre}: sin paths, se carga en todas las sesiones")
    if "**/*" in patrones:
        informe.avisos.append(f"{nombre}: «**/*» solo retrasa la carga al primer archivo leído")
    elif archivos is not None and patrones and not de_la_base:
        # Una copia del stack sirve a todo proyecto con esa tecnología; basta
        # que un patrón cargue aquí.
        vacios = [p for p in patrones if not any(coincide(p, a) for a in archivos)]
        if relativa.startswith("rules/tech/") and len(vacios) == len(patrones):
            informe.avisos.append(f"{nombre}: ningún patrón coincide; carga cuando el proyecto tenga esos "
                                  f'archivos. Si no la usa, quítela con menos = ["{archivo.stem}"] en devkit.toml')
        elif not relativa.startswith("rules/tech/"):
            informe.errores += [f"{nombre}: el patrón «{p}» no coincide con ningún archivo" for p in vacios]
    if not re.search(r"^# ", cuerpo, re.M):
        informe.avisos.append(f"{nombre}: sin título «# »")
    for revisar in revisiones:
        informe.avisos += [f"{nombre}: {aviso}" for aviso in revisar(relativa, texto)]


def validar_skill(informe: Informe, archivo: Path) -> None:
    texto, nombre_archivo = leer_texto(archivo), archivo.as_posix()
    campos, cuerpo = leer_frontmatter(texto)
    if campos is None or campos.get("__roto__"):
        informe.errores.append(f"{nombre_archivo}: falta frontmatter válido")
        return
    nombre = campos.get("name") or archivo.parent.name
    if not isinstance(nombre, str) or not re.fullmatch(rf"[a-z0-9-]{{1,{MAX_NOMBRE_SKILL}}}", nombre):
        informe.errores.append(f"{nombre_archivo}: name «{nombre}» solo minúsculas, números y guiones, "
                               f"≤ {MAX_NOMBRE_SKILL}")
    elif re.search(r"anthropic|claude", nombre):
        informe.errores.append(f"{nombre_archivo}: name con palabra reservada")
    descripcion = campos.get("description")
    if not descripcion or not isinstance(descripcion, str):
        informe.errores.append(f"{nombre_archivo}: falta description (qué hace y cuándo usarla)")
    else:
        if len(descripcion) > MAX_DESCRIPCION_SKILL:
            informe.errores.append(f"{nombre_archivo}: description de {len(descripcion)} caracteres "
                                   f"(máximo {MAX_DESCRIPCION_SKILL})")
        if re.search(r"<[a-zA-Z/]", descripcion):
            informe.errores.append(f"{nombre_archivo}: description con etiquetas XML")
        if not re.search(r"\b(usar|úsese|use|cuando|when)\b", descripcion, re.I):
            informe.avisos.append(f"{nombre_archivo}: description sin el «cuándo usarla»")
    lineas = texto.count("\n") + 1
    if lineas > MAX_LINEAS_SKILL:
        informe.errores.append(f"{nombre_archivo}: {lineas} líneas (máximo {MAX_LINEAS_SKILL}); "
                               "mover detalle a archivos de apoyo")
    for enlace in re.findall(r"\]\(([^)#:]+)\)", cuerpo):
        if "\\" in enlace:
            informe.errores.append(f"{nombre_archivo}: ruta con barra invertida «{enlace}»")
        elif not (archivo.parent / enlace).exists():
            informe.errores.append(f"{nombre_archivo}: enlace roto «{enlace}»")


def validar_claude_md(informe: Informe, archivo: Path) -> None:
    lineas = leer_texto(archivo).count("\n") + 1
    if lineas > MAX_LINEAS_CLAUDE_MD:
        informe.errores.append(f"{archivo.as_posix()}: {lineas} líneas (máximo {MAX_LINEAS_CLAUDE_MD})")


def validar_referencias(informe: Informe, referentes: Iterable[Path], conocidas: set[str]) -> None:
    """Las reglas citadas por su ruta en `rules/` y los hermanos de su carpeta."""
    for archivo in referentes:
        texto = archivo.read_text(encoding="utf-8", errors="ignore")
        for citada in sorted(set(re.findall(r"`?((?:core|tech|project)/[\w./-]+?\.md)", texto))):
            if f"rules/{citada}" not in conocidas:
                informe.errores.append(f"{archivo.as_posix()}: referencia a «{citada}», que no existe")
        for citada in sorted(set(re.findall(r"`([\w-]+\.md)`", texto))):
            if citada not in ARCHIVOS_CONOCIDOS and not (archivo.parent / citada).exists():
                informe.errores.append(f"{archivo.as_posix()}: referencia a «{citada}», que no está en su carpeta")


def validar_nombres(informe: Informe, archivos: dict[str, Path]) -> None:
    """Minúsculas y guiones; los scripts de Python, en snake_case (PEP 8)."""
    fuera: set[str] = set()
    for relativa, archivo in archivos.items():
        partes = relativa.split("/")
        if partes[0] not in ("rules", "skills", "hooks") or archivo.name in ARCHIVOS_CONOCIDOS:
            continue
        for profundidad, parte in enumerate(partes[1:-1], 2):
            if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", parte):
                fuera.add(archivo.parents[len(partes) - profundidad].as_posix())
        patron = r"[a-z0-9_]+" if archivo.suffix == ".py" else r"[a-z0-9][a-z0-9-]*"
        if not re.fullmatch(patron, archivo.stem):
            fuera.add(archivo.as_posix())
    informe.errores += [f"{ruta}: nombre fuera de convención (minúsculas, kebab-case)" for ruta in sorted(fuera)]


def normalizar(linea: str) -> str:
    linea = re.sub(r"^[\s>*|#-]*(\d+\.\s*)?", "", linea).strip(" |").lower()
    return re.sub(r"[`*_«»\s]+", " ", linea).strip()


def validar_repeticion(informe: Informe, todas: dict[str, Path], propias: set[str]) -> None:
    """Una frase en dos reglas, señal de una idea en dos sitios. Solo se informa
    la que toca una regla de `propias`."""
    vistas: dict[str, set[str]] = {}
    for relativa, archivo in todas.items():
        for linea in leer_frontmatter(leer_texto(archivo))[1].splitlines():
            clave = normalizar(linea)
            if len(clave) >= 60 and not set(clave) <= set("-: "):
                vistas.setdefault(clave, set()).add(relativa)
    for clave, donde in vistas.items():
        if len(donde) > 1 and donde & propias:
            nombres = ", ".join(sorted(r.removeprefix("rules/") for r in donde))
            informe.avisos.append(f"texto repetido en {nombres}: «{clave[:70]}…»")


def validar_hooks(informe: Informe, nombre: str, ajustes: dict[str, Any], existe: Callable[[str], bool]) -> None:
    for evento, grupos in ajustes.get("hooks", {}).items():
        for grupo in grupos:
            matcher = grupo.get("matcher", "")
            if re.search(r"\bBash\b", matcher) and "PowerShell" not in matcher:
                informe.avisos.append(f"{nombre}: {evento} vigila Bash y no PowerShell; en Windows se escapa")
            for hook in grupo.get("hooks", []):
                if hook.get("type") != "command":
                    continue
                comando, argumentos = hook.get("command", ""), hook.get("args")
                if re.search(r"\$CLAUDE_PROJECT_DIR\b", " ".join([comando, *(argumentos or [])])):
                    informe.errores.append(f"{nombre}: {evento} usa $CLAUDE_PROJECT_DIR sin llaves; "
                                           "en PowerShell llega vacío")
                if argumentos is None and " " in comando.strip():
                    informe.avisos.append(f"{nombre}: {evento} pasa por shell; usar command + args conserva "
                                          "el código de salida")
                # Un script ausente hace salir al intérprete con 2 y bloquearía todo.
                for argumento in argumentos or []:
                    if argumento.endswith(EXTENSIONES_DE_SCRIPT) and not existe(argumento):
                        informe.errores.append(f"{nombre}: {evento} apunta a {argumento}, que no existe")


def excluida(ruta: Path, patrones: list[str]) -> bool:
    return any(coincide(p, ruta.as_posix()) for p in patrones)


def cargadas_al_tocar(objetivo: str, candidatas: Iterable[Path], fijas: list[Path]) -> list[Path]:
    cargadas = []
    for archivo in candidatas:
        patrones = patrones_de(leer_frontmatter(leer_texto(archivo))[0])
        if not patrones or any(coincide(p, objetivo) for p in patrones):
            cargadas.append(archivo)
    return cargadas + fijas


def validar_base(base: dict[str, Path], biblioteca: dict[str, Path], *, ajustes: Path | None = None,
                 marca: str = "", revisiones: Sequence[Revision] = (), home: Path | None = None,
                 base_de_la_maquina: dict[str, Path] | None = None) -> Informe:
    """La base y la biblioteca de una organización, tal como están en sus capas,
    y lo de su base editado en la carpeta global `home` sin guardar.

    `marca` es lo que `ajustes` pone en lugar de la carpeta global.
    """
    informe = Informe()
    editadas = de_la_maquina(home, base, base_de_la_maquina)[1] if home else {}
    for relativa, archivo in {**reglas(base), **reglas(biblioteca)}.items():
        validar_regla(informe, archivo, relativa, None, revisiones, de_la_base=True)
    for relativa, archivo in editadas.items():
        validar_regla(informe, archivo, relativa, None, revisiones, de_la_base=True)
    for archivo in {**skills(base), **skills(biblioteca)}.values():
        validar_skill(informe, archivo)
    if "CLAUDE.md" in base:
        validar_claude_md(informe, base["CLAUDE.md"])
    validar_referencias(informe, reglas(base).values(), set(reglas(base)))
    validar_nombres(informe, base)
    validar_repeticion(informe, reglas(base), set(reglas(base)))
    if ajustes is not None:
        def existe(argumento: str) -> bool:
            if argumento.startswith(f"{marca}/"):
                return argumento.removeprefix(f"{marca}/") in base
            return Path(argumento).exists()

        validar_hooks(informe, ajustes.as_posix(), leer_json_de_claude(ajustes, informe), existe)
    return informe


def de_la_maquina(home: Path, base: dict[str, Path],
                  base_de_la_maquina: dict[str, Path] | None = None) -> tuple[dict[str, Path], dict[str, Path]]:
    """Las reglas personales de la carpeta global y las de `base` editadas allí.

    La carpeta reúne las bases de todas las organizaciones (`base_de_la_maquina`);
    lo que trae otra no es personal ni de esta organización.
    """
    reunida = base if base_de_la_maquina is None else base_de_la_maquina
    personales, editadas = {}, {}
    for carpeta, archivo in de_la_carpeta(home / "rules").items():
        relativa = f"rules/{carpeta}"
        if not relativa.endswith(".md"):
            continue
        if relativa not in reunida:
            personales[relativa] = archivo
        elif base.get(relativa) == reunida[relativa] and leer_texto(archivo) != leer_texto(reunida[relativa]):
            editadas[relativa] = archivo
    return personales, editadas


def excluidos_de(raiz: Path, informe: Informe | None = None) -> list[str]:
    """Los `claudeMdExcludes` del proyecto; un JSON roto queda en `informe`."""
    informe = informe or Informe()
    return [patron for nombre in ("settings.json", "settings.local.json")
            for patron in leer_json_de_claude(raiz / ".claude" / nombre, informe).get("claudeMdExcludes", [])]


def cargables(raiz: Path, base_de_la_maquina: dict[str, Path], home: Path,
              excluidos: list[str]) -> tuple[list[Path], list[Path]]:
    """Las reglas que el proyecto puede cargar y los `CLAUDE.md` que carga siempre."""
    # Claude Code lee la base de todas las organizaciones en la carpeta global,
    # con lo editado allí.
    candidatas = [home / r if (home / r).is_file() else a for r, a in reglas(base_de_la_maquina).items()
                  if not excluida(home / r, excluidos)]
    personales = de_la_maquina(home, base_de_la_maquina)[0]
    candidatas += [a for a in [*personales.values(), *reglas(de_la_carpeta(raiz / ".claude")).values()]
                   if not excluida(a, excluidos)]
    fijas = [base_de_la_maquina.get("CLAUDE.md", home / "CLAUDE.md"), raiz / "CLAUDE.md", raiz / ".claude/CLAUDE.md"]
    return candidatas, [f for f in fijas if f.is_file()]


def validar_proyecto(raiz: Path, base: dict[str, Path], *, home: Path, compartido: bool = False,
                     central: str = "", muestras: Sequence[str] = (), tope: int = TOPE_DE_TOKENS,
                     revisiones: Sequence[Revision] = (), base_de_la_maquina: dict[str, Path] | None = None) -> Informe:
    """El proyecto contra la base de su organización. Las copias literales de
    la base se validan con ella; aquí solo se comparan."""
    informe, claude = Informe(), raiz / ".claude"
    personales, editadas = de_la_maquina(home, base, base_de_la_maquina)
    for relativa, archivo in personales.items():
        validar_regla(informe, archivo, relativa, None, (), de_la_base=True)
    for relativa, archivo in editadas.items():
        validar_regla(informe, archivo, relativa, None, revisiones, de_la_base=True)
    archivos = archivos_del_proyecto(raiz)
    excluidos = excluidos_de(raiz, informe)
    propios = de_la_carpeta(claude)
    literales = {r for r, a in propios.items() if r in base and leer_texto(a) == leer_texto(base[r])}
    editables = {r: a for r, a in propios.items() if r not in literales}

    for relativa, archivo in reglas(editables).items():
        validar_regla(informe, archivo, relativa, archivos, revisiones, de_la_base=relativa in base)
    for archivo in skills(editables).values():
        validar_skill(informe, archivo)
    instrucciones = [f for f in (raiz / "CLAUDE.md", claude / "CLAUDE.md") if f.is_file()]
    for archivo in instrucciones:
        validar_claude_md(informe, archivo)
    referentes = [a for r, a in editables.items() if r.endswith(".md") and r.startswith(("rules/", "skills/"))]
    conocidas = set(reglas(propios)) | set(reglas(base)) | set(personales)
    validar_referencias(informe, referentes + instrucciones, conocidas)
    validar_copias(informe, propios, base, home, excluidos)
    if compartido:
        validar_autocontenido(informe, raiz, central)
    validar_nombres(informe, editables)
    validar_repeticion(informe, reglas(propios), set(reglas(editables)))
    for nombre in ("settings.json", "settings.local.json"):
        validar_hooks(informe, (claude / nombre).as_posix(), leer_json_de_claude(claude / nombre, informe),
                      lambda argumento: Path(argumento.replace(VARIABLE_DEL_PROYECTO, str(raiz))).exists())

    reunida = base if base_de_la_maquina is None else base_de_la_maquina
    candidatas, fijas = cargables(raiz, reunida, home, excluidos)
    for muestra in muestras:
        cargadas = cargadas_al_tocar(muestra, candidatas, fijas)
        peso = sum(archivo.stat().st_size for archivo in cargadas)
        tokens = peso / BYTES_POR_TOKEN
        informe.costos.append(f"costo al tocar {muestra}: {contar(len(cargadas), 'archivo')}, {peso / 1024:.1f} KB, "
                              f"~{tokens / 1000:.1f}k tokens")
        if tokens > tope:
            informe.errores.append(f"{muestra}: ~{tokens / 1000:.1f}k tokens al tocarlo, "
                                   f"sobre el tope de {tope / 1000:.0f}k")
    return informe


def validar_copias(informe: Informe, propios: dict[str, Path], base: dict[str, Path], home: Path,
                   excluidos: list[str]) -> None:
    """Las copias de la base en el proyecto, contra la base de su organización."""
    for relativa, original in reglas(base).items():
        if relativa not in propios:
            continue
        if leer_texto(propios[relativa]) != leer_texto(original):
            informe.avisos.append(f"{relativa}: la copia del proyecto difiere de la base de su organización; "
                                  "`apply` la restaura")
        if not excluida(home / relativa, excluidos):
            informe.avisos.append(f"{relativa}: está en la base y en el proyecto sin claudeMdExcludes; "
                                  "se carga dos veces")
    # En una skill copiada gana la de la carpeta global por nombre; la copia
    # desfasada solo la ve quien no la tiene.
    copiadas = {r.split("/")[1] for r in propios if r.startswith("skills/")}
    for relativa, original in base.items():
        if relativa.startswith("skills/") and relativa.split("/")[1] in copiadas:
            if relativa not in propios or leer_texto(propios[relativa]) != leer_texto(original):
                informe.avisos.append(f"{relativa}: copia del proyecto desfasada de la base")


def validar_autocontenido(informe: Informe, raiz: Path, central: str) -> None:
    """Un proyecto compartido no nombra nada que quien lo clona no tenga."""
    # Un nombre sin guion, como `config`, también es una carpeta del proyecto.
    patron = re.compile(FUERA_DEL_REPOSITORIO + (rf"|\b{re.escape(central)}\b" if "-" in central else ""))
    propios = [raiz / "CLAUDE.md", *sorted((raiz / ".claude/rules/project").rglob("*.md"))]
    for archivo in (a for a in propios if a.is_file()):
        for numero, linea in enumerate(archivo.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if hallado := patron.search(linea):
                informe.errores.append(f"{archivo.as_posix()}:{numero}: nombra «{hallado.group(0)}», que no "
                                       "viaja con el repositorio; va en CLAUDE.local.md")
