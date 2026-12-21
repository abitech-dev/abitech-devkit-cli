"""Sincroniza la configuración de los agentes de IA.

Un agente no carga una regla enlazada desde fuera, así que cada destino lleva
una copia y el repositorio central guarda la versión de cada uno.
"""

import argparse
import functools
import itertools
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any, NamedTuple, NoReturn, cast

from abitech_devkit import (
    DISTRIBUCION,
    __version__,
    adaptadores,
    alta,
    biblioteca,
    config,
    deteccion,
    esquema,
    fs,
    git,
    inicio,
    maquina,
    paquetes,
    plan,
    propuesta,
)
from abitech_devkit.errores import DevkitError
from abitech_devkit.texto import contar


class Verbo(NamedTuple):
    resumen: str
    descripcion: str
    ejemplos: tuple[str, ...]


VERBOS = {
    "init": Verbo(
        "crea el repositorio de configuración de una organización",
        "Crea en una carpeta nueva el repositorio de configuración, con git,\n"
        "devkit.toml, la plantilla de proyecto, la CI, CODEOWNERS y el README, y\n"
        "lo anota en esta máquina como join. Declara los packs que encuentra\n"
        "instalados.",
        ("devkit init acme-devkit-config",)),
    "join": Verbo(
        "anota en esta máquina un repositorio de configuración clonado",
        "Anota el repositorio en machine.toml. El primero queda como principal y\n"
        "los siguientes se suman como otras organizaciones. Lista los proyectos\n"
        "que aún no tienen carpeta en esta máquina.",
        ("devkit join ~/dev/acme-devkit-config",)),
    "add": Verbo(
        "declara un proyecto y anota su carpeta en esta máquina",
        "Declara el proyecto en devkit.toml con lo que propone detect, o con\n"
        "--perfil y --mas, y anota su carpeta en machine.toml. Si el proyecto ya\n"
        "está declarado, solo anota su carpeta.",
        ("devkit add ~/dev/mi-app", "devkit add ~/dev/mi-app --perfil python --mas docker")),
    "detect": Verbo(
        "propone las reglas de la biblioteca para un proyecto",
        "Lee los archivos del proyecto y propone su entrada de devkit.toml, con\n"
        "el perfil que más reglas cubre y lo que falta en mas. No escribe nada.",
        ("devkit detect ~/dev/mi-app",)),
    "status": Verbo(
        "diferencias entre el repositorio de configuración y cada destino",
        "Compara cada destino con el repositorio de configuración, por agente, y\n"
        "avisa si el repositorio no trajo lo nuevo de origin. Sale con 1 ante\n"
        "diferencias o atraso.",
        ("devkit status", "devkit status mi-app")),
    "plan": Verbo(
        "lo que apply crearía, cambiaría o borraría, sin escribir",
        "Muestra cada archivo que apply crearía, cambiaría o borraría en el\n"
        "destino, sin escribir nada. Sale con 1 si hay cambios.",
        ("devkit plan global", "devkit plan mi-app")),
    "apply": Verbo(
        "copia la versión guardada a cada destino",
        "Muestra el plan y, tras confirmar o con --si, respalda lo que borra o\n"
        "cambia y copia al destino la versión del repositorio de configuración.\n"
        "Lo editado en el destino sin guardar se pierde; guárdelo antes con save.",
        ("devkit apply global", "devkit apply mi-app --si")),
    "save": Verbo(
        "guarda en el repositorio de configuración lo editado en el destino",
        "Muestra cada archivo que crearía, cambiaría o borraría en el repositorio\n"
        "de configuración y, tras confirmar o con --si, guarda lo editado en el\n"
        "destino. Con --pr lo propone en una rama nueva con su PR.",
        ("devkit save mi-app", "devkit save mi-app --pr")),
    "check": Verbo(
        "valida la configuración y mide su costo de contexto",
        "Valida la base, la biblioteca y cada proyecto: el esquema, las reglas,\n"
        "las skills y los hooks. Mide su costo de contexto sin llamar al modelo.\n"
        "Sale con 1 si algo no pasa.",
        ("devkit check", "devkit check mi-app", "devkit --central . check    # en la CI del repositorio")),
    "test": Verbo(
        "corre con el modelo los casos de comportamiento de un proyecto",
        "Abre una sesión de claude por cada caso de comportamiento de las reglas\n"
        "del proyecto y comprueba la respuesta. Llama al modelo y consume tokens.\n"
        "Lo que sigue al proyecto pasa al probador.",
        ("devkit test mi-app",)),
    "doctor": Verbo(
        "revisa las versiones y las rutas de esta máquina",
        "Muestra Python, el motor, los packs, machine.toml, el repositorio de\n"
        "configuración y si carga, git, claude, uv y el python de los hooks. No\n"
        "escribe nada. Sale con 1 si falta algo que el motor necesita.",
        ("devkit doctor",)),
}
GRUPOS_DE_VERBOS = {
    "Empezar": ("init", "join", "add", "detect"),
    "A diario": ("status", "plan", "apply", "save"),
    "Calidad": ("check", "test", "doctor"),
}
CON_OBJETIVO = ("status", "plan", "apply", "save", "check")


# Lo que argparse escribe en inglés; un mensaje sin traducción sale tal cual.
ERRORES_DE_USO = (
    (re.compile(r"the following arguments are required: (.+)"), r"faltan argumentos: \1"),
    (re.compile(r"unrecognized arguments: (.+)"), r"argumentos desconocidos: \1"),
    (re.compile(r"invalid choice: (.+) \(choose from (.+)\)"), r"opción no válida: \1 (elija entre \2)"),
    (re.compile(r"expected at least one argument"), "falta al menos un valor"),
    (re.compile(r"expected one argument"), "falta su valor"),
    (re.compile(r"^argument "), "argumento "),
)


class Formato(argparse.RawDescriptionHelpFormatter):
    def add_usage(self, usage: str | None, actions: Any, groups: Any, prefix: str | None = None) -> None:
        super().add_usage(usage, actions, groups, "uso: " if prefix is None else prefix)


class Parser(argparse.ArgumentParser):
    """argparse en español, con cada argumento en «argumentos» u «opciones»."""

    def __init__(self, **opciones: Any) -> None:
        super().__init__(**{**opciones, "add_help": False, "formatter_class": Formato})
        self.argumentos = self.add_argument_group("argumentos")
        self.opciones = self.add_argument_group("opciones")
        self.opciones.add_argument("-h", "--help", action="help", help="muestra esta ayuda y sale")

    def error(self, message: str) -> NoReturn:
        for patron, traduccion in ERRORES_DE_USO:
            message = patron.sub(traduccion, message)
        if "'pull'" in message:
            message += "\npull se llama ahora save; use devkit save, o devkit save --si sin terminal."
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: error: {message}\n")


def ayuda_general() -> str:
    """Los verbos agrupados por el momento en que se usan."""
    bloques = ["\n".join([f"{grupo}:", *(f"  {verbo:<8}{VERBOS[verbo].resumen}" for verbo in verbos)])
               for grupo, verbos in GRUPOS_DE_VERBOS.items()]
    return "\n\n".join([*bloques, "La ayuda de cada verbo sale con devkit <verbo> --help."])


def construir_parser() -> argparse.ArgumentParser:
    parser = Parser(prog="devkit", usage="devkit [opciones] <verbo> ...", description=__doc__.splitlines()[0],
                    epilog=ayuda_general())
    parser.opciones.add_argument("--version", action="version", version=f"devkit {__version__}",
                                 help="muestra la versión y sale")
    ayuda_del_central = ("ruta del repositorio de configuración principal; pisa DEVKIT_CENTRAL y la clave "
                         "central de machine.toml")
    parser.opciones.add_argument("--central", metavar="RUTA", help=ayuda_del_central)
    verbos = parser.add_subparsers(dest="verbo", metavar="<verbo>", help=argparse.SUPPRESS, prog="devkit")
    subs = {}
    for verbo, (_, descripcion, ejemplos) in VERBOS.items():
        sub = subs[verbo] = verbos.add_parser(verbo, description=descripcion,
                                              epilog="ejemplos:\n" + "\n".join(f"  {e}" for e in ejemplos))
        # Tras el verbo también vale; sin indicarla ahí, no pisa la de antes.
        sub.opciones.add_argument("--central", metavar="RUTA", default=argparse.SUPPRESS, help=ayuda_del_central)
    for verbo in CON_OBJETIVO:
        subs[verbo].argumentos.add_argument("objetivo", nargs="?", default="todo",
                                            help="global, un proyecto, . (el de la carpeta actual) o todo")
    for verbo in ("apply", "save"):
        subs[verbo].opciones.add_argument("-y", "--si", "--yes", dest="si", action="store_true",
                                          help="escribe sin preguntar")
    subs["save"].opciones.add_argument("--pr", action="store_true",
                                       help="guarda en una rama nueva sacada de main y abre su PR")
    subs["apply"].opciones.add_argument("--pr", action="store_true",
                                        help="aplica cada proyecto compartido en una rama nueva de su "
                                             "repositorio y abre su PR")
    subs["test"].argumentos.add_argument("objetivo", help="proyecto, o . para el de la carpeta actual")
    subs["test"].argumentos.add_argument("opciones", nargs=argparse.REMAINDER, help="se pasan al probador")
    subs["join"].argumentos.add_argument("ruta", help="carpeta donde clonó el repositorio de configuración")
    subs["init"].argumentos.add_argument("ruta", help="carpeta nueva, por ejemplo acme-devkit-config")
    for verbo in ("detect", "add"):
        subs[verbo].argumentos.add_argument("ruta", nargs="?", default=".",
                                            help="carpeta del proyecto; por defecto, la actual")
    subs["detect"].opciones.add_argument("--organizacion", metavar="NOMBRE", help="organización de machine.toml "
                                         "cuya biblioteca usa; por defecto, la principal")
    add = subs["add"].opciones
    add.add_argument("--nombre", help="nombre en devkit.toml; por defecto, el de la carpeta")
    add.add_argument("--perfil", help="perfil que hereda; sin él ni --mas, el que propone detect")
    add.add_argument("--mas", metavar="PIEZA", nargs="+", default=[],
                     help="reglas o skills que suma al perfil; va después de la ruta")
    add.add_argument("--modo", choices=("privado", "compartido"), help="por defecto, privado")
    add.add_argument("--organizacion", metavar="NOMBRE", help="organización de machine.toml donde se declara; "
                     "con más de una, obligatoria fuera de una terminal")
    return parser


def objetivos(configuracion: dict[str, Any], nombre: str) -> list[str]:
    sin_destino = configuracion["sin_destino"]
    todos = ["global", *[p for p in configuracion["proyectos"] if p not in sin_destino]]
    elegidos = [t for t in todos if nombre in ("todo", t)]
    if not elegidos:
        if nombre in sin_destino:
            raise DevkitError(f"{nombre} no tiene destino en esta máquina. Anote su carpeta corriendo "
                              f"`devkit add --nombre {nombre}` en ella.")
        raise DevkitError(f"Destino desconocido: {nombre}. Opciones: todo, " + ", ".join(todos))
    return elegidos


def proyecto_de_la_carpeta(configuracion: dict[str, Any], carpeta: Path) -> str:
    """El proyecto cuyo destino contiene la carpeta; es el objetivo `.`."""
    def contiene(destino: Path, ruta: Path) -> bool:
        return destino == ruta or destino in ruta.parents

    destinos = [(Path(os.path.expanduser(p["destino"])), etiqueta)
                for etiqueta, p in configuracion["proyectos"].items() if "destino" in p]
    dentro = [(d, e) for d, e in destinos if contiene(d, carpeta)]
    if not dentro:
        # Un enlace en el camino, como /var en macOS. Resolver tarda segundos
        # en WSL, así que solo se resuelven destinos con un nombre de la ruta.
        real = carpeta.resolve()
        nombres = {parte.casefold() for parte in real.parts}
        dentro = [(r, e) for d, e in destinos if d.name.casefold() in nombres
                  and contiene(r := d.resolve(), real)]
    if not dentro:
        raise DevkitError(f"Ningún proyecto tiene su destino en {carpeta}; indíquelo por su nombre.")
    return cast(str, max(dentro, key=lambda par: len(par[0].parts))[1])


def exigir_configuracion_valida(configuracion: dict[str, Any], nombre: str) -> None:
    """Detiene el verbo antes de escribir si la configuración del objetivo
    tiene errores; los de otro proyecto no lo detienen."""
    elegidos = set(objetivos(configuracion, nombre))
    ajenos = tuple(prefijo for etiqueta in configuracion["proyectos"] if etiqueta not in elegidos
                   for prefijo in (f"{etiqueta}: ", f"{etiqueta}."))
    # Un proyecto se revisa con su organización; lo de otra no lo detiene.
    revisada = configuracion if nombre in ("todo", "global") else config.organizacion_de(configuracion, nombre)
    errores = [error for error in biblioteca.revisar(revisada) if not error.startswith(ajenos)]
    if errores:
        raise DevkitError("\n".join(errores) + "\nCorríjalo en devkit.toml; nada se escribió.")


def exigir_destinos(configuracion: dict[str, Any], nombre: str, verbo: str) -> None:
    """Detiene el verbo si falta la carpeta de un proyecto nombrado o un
    espejo de `global` que lee; en `todo` se omiten con aviso."""
    if nombre == "todo" or (nombre == "global" and verbo == "save"):
        return
    if nombre != "global":
        destino = plan.destino_de(configuracion, nombre)
        if not fs.disco().existe(destino):
            raise DevkitError(f"{nombre}: la carpeta {destino} no existe. Clone el proyecto ahí o, si está en otra "
                              f"carpeta, cambie su ruta en [destinos] de {maquina.ruta()}.")
        return
    for espejo in map(maquina.expandir, configuracion["global"].get("espejos", [])):
        if not fs.disco().existe(espejo):
            raise DevkitError(f"global: el espejo {espejo} no existe o no está disponible. Créelo o quítelo de "
                              f"espejos en {maquina.ruta()}.")


def imprimir_avisos(configuracion: dict[str, Any], etiqueta: str) -> None:
    for aviso in adaptadores.avisos(config.organizacion_de(configuracion, etiqueta), etiqueta):
        print(f"  aviso: {aviso}")


def carpeta_de_respaldos() -> Path:
    return maquina.ruta().parent / "respaldos"


def mostrar_planes(nombre: str, configuracion: dict[str, Any]) -> dict[str, list[plan.Cambio]]:
    """Imprime el plan de cada destino y devuelve los cambios de los que tienen."""
    con_cambios = {}
    for etiqueta in objetivos(configuracion, nombre):
        destino = plan.destino_de(configuracion, etiqueta)
        # El destino global se crea; un proyecto sin carpeta solo llega aquí en `todo`.
        if etiqueta != "global" and not fs.disco().existe(destino):
            print(f"{etiqueta}: el destino {destino} no existe; se omite.")
            continue
        cambios = plan.calcular(configuracion, etiqueta)
        print(f"{etiqueta}: {contar(len(cambios), 'cambio') if cambios else 'sin cambios'}")
        for cambio in cambios:
            claves = f" ({', '.join(cambio.claves)})" if cambio.claves else ""
            print(f"  {cambio.operacion}: {plan.mostrada(cambio.ruta, destino)}{claves}")
        borrados = sum(cambio.operacion == "borrar" for cambio in cambios)
        if borrados:
            cuantos = "borra 1 archivo; apply lo" if borrados == 1 else f"borran {borrados} archivos; apply los"
            print(f"  ATENCIÓN: se {cuantos} respalda antes en {carpeta_de_respaldos()}.")
        imprimir_avisos(configuracion, etiqueta)
        if cambios:
            con_cambios[etiqueta] = cambios
    return con_cambios


def planificar(nombre: str, configuracion: dict[str, Any]) -> int:
    return 1 if mostrar_planes(nombre, configuracion) else 0


def confirmar(sin_preguntar: bool, accion: str) -> bool:
    """Una sesión sin terminal no puede responder; escribe solo con `--si`.
    `accion` es el infinitivo de la pregunta, como «aplicar»."""
    sin_terminal = f"Nada escrito. Fuera de una terminal, use --si para {accion} estos cambios."
    if sin_preguntar:
        return True
    if not sys.stdin.isatty():
        print(sin_terminal)
        return False
    try:
        respuesta = input(f"¿{accion.capitalize()} estos cambios? [s/N] ")
    except EOFError:
        # En Windows el dispositivo nulo dice ser una terminal y no responde.
        print(f"\n{sin_terminal}")
        return False
    if respuesta.strip().lower() in ("s", "si", "sí", "y", "yes"):
        return True
    print("Nada escrito.")
    return False


def aplicar_con_pr(nombre: str, configuracion: dict[str, Any]) -> int:
    """Abre un PR por proyecto compartido del objetivo; el PR es la confirmación."""
    if nombre == "global":
        raise DevkitError("apply --pr pide un proyecto o todo; la carpeta global no tiene PR.")
    fallidos = 0
    for etiqueta in objetivos(configuracion, nombre):
        if etiqueta == "global":
            continue
        suya = config.organizacion_de(configuracion, etiqueta)
        if suya["proyectos"][etiqueta]["modo"] != "compartido":
            print(f"{etiqueta}: privado; sus reglas no entran a git, así que no hay PR que abrir.")
            continue
        try:
            propuesta.proponer_aplicacion(suya, etiqueta, functools.partial(plan.aplicar, etiqueta=etiqueta))
        except DevkitError as error:
            print(f"{etiqueta}: {error}")
            fallidos += 1
    return 1 if fallidos else 0


def respaldar(configuracion: dict[str, Any], planes: dict[str, list[plan.Cambio]]) -> None:
    """Copia lo que el plan borra o cambia a una carpeta fechada, una por destino.
    Otro `apply` en el mismo segundo usa la misma fecha con `-2`, `-3`…"""
    fechada = carpeta_de_respaldos() / datetime.now().strftime("%Y%m%d-%H%M%S")
    otras = (fechada.with_name(f"{fechada.name}-{n}") for n in itertools.count(2))
    carpeta = next(c for c in itertools.chain([fechada], otras) if not fs.disco().existe(c))
    total = sum(plan.respaldar(cambios, plan.destino_de(configuracion, etiqueta), carpeta / etiqueta)
                for etiqueta, cambios in planes.items())
    if total:
        print(f"Respaldo de {total} {'archivo' if total == 1 else 'archivos'} en {carpeta}.")


def aplicar(nombre: str, configuracion: dict[str, Any], sin_preguntar: bool) -> int:
    """Muestra el plan y lo aplica tras confirmarlo; sin cambios no pregunta."""
    con_cambios = mostrar_planes(nombre, configuracion)
    if not con_cambios:
        return 0
    if not confirmar(sin_preguntar, "aplicar"):
        return 1
    respaldar(configuracion, con_cambios)
    for etiqueta in con_cambios:
        plan.aplicar(configuracion, etiqueta)
    return 0


def exigir_packs_editables(configuracion: dict[str, Any], nombre: str) -> None:
    """Detiene `save` si escribiría en un pack instalado, que la próxima
    versión pisaría."""
    pisadas = []
    for etiqueta in objetivos(configuracion, nombre):
        contexto = config.organizacion_de(configuracion, etiqueta)["contexto"]
        packs = [*contexto.paquetes, *(raiz for o in contexto.organizaciones for raiz in o.paquetes)]
        instalados = [raiz.resolve() for raiz in packs if paquetes.es_copia_instalada(raiz)]
        if instalados:
            pisadas += [ruta for _, ruta in plan.guardados(configuracion, etiqueta)
                        if any(ruta.resolve().is_relative_to(raiz) for raiz in instalados)]
    if pisadas:
        raise DevkitError("save escribiría en un pack instalado, y su próxima versión lo pisaría:\n"
                 + "\n".join(f"  {ruta}" for ruta in pisadas)
                 + "\nInstale el pack en modo editable desde su repositorio; nada se escribió.")


def mostrar_guardados(nombre: str, configuracion: dict[str, Any]) -> list[str]:
    """Imprime lo que `save` escribiría en cada repositorio y devuelve los
    destinos que tienen algo que guardar."""
    con_cambios = []
    for etiqueta in objetivos(configuracion, nombre):
        destino = plan.destino_de(configuracion, etiqueta)
        if not fs.disco().existe(destino):
            print(f"{etiqueta}: el destino {destino} no existe; se omite.")
            continue
        cambios, repositorio = plan.guardados(configuracion, etiqueta), config.organizacion_de(configuracion, etiqueta)["raiz"]
        print(f"{etiqueta}: {contar(len(cambios), 'cambio') + f' en {repositorio}' if cambios else 'sin cambios'}")
        for operacion, ruta in cambios:
            print(f"  {operacion}: {plan.mostrada(ruta, repositorio)}")
        borrados = sum(operacion == "borrar" for operacion, _ in cambios)
        if borrados:
            print(f"  ATENCIÓN: se {'borra 1 archivo' if borrados == 1 else f'borran {borrados} archivos'} del repositorio.")
        if cambios:
            con_cambios.append(etiqueta)
    return con_cambios


def guardar(nombre: str, configuracion: dict[str, Any], sin_preguntar: bool) -> int:
    """Muestra lo que guardaría y lo guarda tras confirmarlo; sin cambios no pregunta."""
    exigir_packs_editables(configuracion, nombre)
    con_cambios = mostrar_guardados(nombre, configuracion)
    if not con_cambios:
        return 0
    if not confirmar(sin_preguntar, "guardar"):
        return 1
    for etiqueta in con_cambios:
        sincronizar("save", etiqueta, configuracion)
    return 0


def sincronizar(verbo: str, nombre: str, configuracion: dict[str, Any]) -> int:
    quedan = [adaptadores.modulo(agente).ejecutar(verbo, etiqueta, suya)
              for etiqueta in objetivos(configuracion, nombre)
              for suya in [config.organizacion_de(configuracion, etiqueta)]
              for agente in adaptadores.activos(suya, etiqueta)]
    return 1 if any(quedan) else 0


def repositorios_del_objetivo(configuracion: dict[str, Any], nombre: str) -> list[Path]:
    """Los repositorios de configuración de los que sale el objetivo."""
    contexto = configuracion["contexto"]
    if nombre == "global":
        return [contexto.raiz, *(organizacion.raiz for organizacion in contexto.organizaciones)]
    if nombre == "todo":
        return [organizacion["contexto"].raiz for organizacion in config.cargadas(configuracion)]
    return [config.organizacion_de(configuracion, nombre)["contexto"].raiz]


def estado(nombre: str, configuracion: dict[str, Any]) -> int:
    # Origin se consulta mientras se compara; el hook de inicio espera poco.
    with ThreadPoolExecutor() as hilos:
        consultas = {r: hilos.submit(git.esta_atrasado, r) for r in repositorios_del_objetivo(configuracion, nombre)}
        diferencias = sincronizar("status", nombre, configuracion)
        atrasados = [repositorio for repositorio, consulta in consultas.items() if consulta.result()]
    hooks = [hook_de_commits_pendiente(configuracion, etiqueta) for etiqueta in objetivos(configuracion, nombre)
             if etiqueta != "global"]
    for repositorio in atrasados:
        print(f"{repositorio.name}: hay cambios en origin sin traer; corra `git -C {repositorio.as_posix()} pull`.")
    return 1 if diferencias or atrasados or any(hooks) else 0


def hook_de_commits_pendiente(configuracion: dict[str, Any], etiqueta: str) -> bool:
    """Imprime lo que `apply` cambiaría en el hook de git del proyecto; dice si hay algo."""
    destino = plan.destino_de(configuracion, etiqueta)
    cambios = plan.hook_de_commits_pendiente(configuracion, etiqueta) if fs.disco().existe(destino) else []
    if cambios:
        print(f"{etiqueta} (git): {contar(len(cambios), 'diferencia')}")
        for operacion, ruta in cambios:
            print(f"  {operacion}: {plan.mostrada(ruta, destino)}")
    return bool(cambios)


def validar(configuracion: dict[str, Any], etiqueta: str, revisados: list[str]) -> bool:
    """Los errores de configuración del proyecto y los que halla cada agente.
    De un proyecto sin destino en esta máquina, solo su configuración."""
    errores = biblioteca.del_proyecto(revisados, etiqueta)
    con_destino = etiqueta not in configuracion["sin_destino"]
    configuracion = config.organizacion_de(configuracion, etiqueta)
    if con_destino:
        # Van antes de los validadores para que el resumen de cada uno los cuente.
        for revisor in adaptadores.funciones(configuracion, etiqueta, "errores"):
            errores += cast(list[str], revisor(configuracion, etiqueta))
    if not con_destino and not errores:
        return False
    print(f"{etiqueta}:" if con_destino else f"{etiqueta} (sin destino en esta máquina):")
    for error in errores:
        print(f"  ERROR  {error}")
    validadores = adaptadores.funciones(configuracion, etiqueta, "validar") if con_destino else []
    configuracion = {**configuracion, "errores_de_configuracion": errores}
    # Corre cada agente aunque otro ya haya fallado.
    fallidos = [validador(configuracion, etiqueta) for validador in validadores]
    return bool(errores) or any(fallidos)


def validar_bases(configuracion: dict[str, Any]) -> bool:
    """La base y la biblioteca de cada organización, con cada agente que sabe validarlas."""
    organizaciones = configuracion.get("por_organizacion") or {"": configuracion}
    fallidos = []
    for nombre, organizacion in organizaciones.items():
        validadores = adaptadores.funciones(organizacion, "global", "validar_base")
        if validadores:
            print("global:" if len(organizaciones) == 1 else f"global de {nombre}:")
        fallidos += [validador(organizacion) for validador in validadores]
    return any(fallidos)


def probar(configuracion: dict[str, Any], etiqueta: str, opciones: list[str]) -> int:
    configuracion = config.organizacion_de(configuracion, etiqueta)
    probadores = adaptadores.funciones(configuracion, etiqueta, "probar")
    if not probadores:
        raise DevkitError(f"ningún agente de {etiqueta} sabe probar reglas; "
                          f"agentes activos: {', '.join(adaptadores.activos(configuracion, etiqueta))}.")
    fallidos = [probador(configuracion, etiqueta, opciones) for probador in probadores]
    return 1 if any(fallidos) else 0


def version_de(programa: str) -> tuple[str, bool]:
    """Lo que el programa dice de su versión, o por qué no la dice, y si respondió."""
    ruta = shutil.which(programa)
    if not ruta:
        return "no instalado", False
    salida = subprocess.run([ruta, "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    if salida.returncode != 0:
        return f"{ruta} no responde a --version (sale con {salida.returncode})", False
    return (salida.stdout or salida.stderr).strip().splitlines()[0], True


def packs_instalados() -> int:
    """Una línea por pack instalado; devuelve cuántos no cumplen el contrato."""
    try:
        instalados = paquetes.registrados()
    except DevkitError as error:
        print(f"packs    {error}")
        return 1
    if not instalados:
        print("packs    ninguno instalado")
    fallos = 0
    for nombre, punto in instalados.items():
        try:
            raiz = paquetes.raiz(nombre, punto)
        except DevkitError as error:
            fallos += 1
            print(f"pack     {error}")
            continue
        numero = punto.dist.version if punto.dist else "sin versión"
        forma = "instalado" if paquetes.es_copia_instalada(raiz) else "editable"
        print(f"pack     {nombre} {numero}, {forma} ({paquetes.paquete(punto)})")
    return fallos


def configuracion_cargada(central: Path, datos_de_maquina: dict[str, Any]) -> int:
    """La carga como cualquier verbo; devuelve 1 si falla."""
    try:
        config.cargar(central, datos_de_maquina)
    except DevkitError as error:
        print(f"carga    {error}")
        return 1
    print("carga    ok")
    return 0


def version_fijada(central: Path) -> None:
    """Compara el motor instalado con el que fija `requirements.txt` del central."""
    requisitos = central / "requirements.txt"
    if not fs.disco().existe(requisitos):
        return
    fijada = re.search(rf"^{re.escape(DISTRIBUCION)}\s*==\s*([^\s;#]+)", fs.leer_texto(requisitos), re.MULTILINE)
    if not fijada:
        return
    if fijada[1] == __version__:
        print(f"fijada   {DISTRIBUCION} {__version__} en requirements.txt ok")
        return
    print(f"fijada   requirements.txt fija {DISTRIBUCION} {fijada[1]} y está instalada la {__version__}; corra "
          f"`uv tool install --force {DISTRIBUCION} --with-requirements {requisitos}`.")


def doctor(indicada: str | None) -> int:
    """Lo que el motor necesita en esta máquina, una línea por pieza; no escribe nada."""
    fallos = 0
    print(f"python   {'.'.join(map(str, sys.version_info[:3]))} ({platform.system()})")
    print(f"devkit   {__version__}")
    fallos += packs_instalados()
    archivo = maquina.ruta()
    print(f"máquina  {archivo} {'ok' if archivo.exists() else '(no existe; ningún proyecto tiene carpeta en esta máquina)'}")
    try:
        datos_de_maquina = maquina.leer()
        central = maquina.ubicar_central(datos_de_maquina, Path.cwd(), indicada)
    except DevkitError as error:
        fallos += 1
        print(f"config   {error}")
    else:
        print(f"config   {central} ok")
        fallos += configuracion_cargada(central, datos_de_maquina)
        version_fijada(central)
    for programa in ("git", "claude", "uv"):
        print(f"{programa:<8} {version_de(programa)[0]}")
    fallos += not shutil.which("git")
    python = maquina.python_de_hooks()
    version, responde = version_de(python)
    print(f"hooks    {python} del PATH, {version}")
    consejo = consejo_de_python(python, responde, platform.system())
    if consejo:
        print(f"         {consejo}")
    return 1 if fallos else 0


def consejo_de_python(python: str, responde: bool, sistema: str) -> str:
    """Qué hacer si los hooks no encuentran `python`; nada si lo encuentran."""
    if responde and python == "python":
        return ""
    if sistema == "Windows":
        return ("Los hooks no correrán. Instale Python 3.11 o mayor o, si es el alias de Microsoft Store, "
                "desactívelo en Configuración > Aplicaciones > Alias de ejecución de aplicaciones.")
    if responde:
        arreglo = ("En Debian o Ubuntu, instale python con `sudo apt install python-is-python3`" if sistema == "Linux"
                   else "Cree en una carpeta del PATH un enlace python que apunte a python3")
        return (f"Los hooks de la máquina usan python3, pero los de un proyecto compartido llaman a python y no "
                f"correrán. {arreglo}.")
    paquetes_de_linux = " (`sudo apt install python3 python-is-python3`)" if sistema == "Linux" else ""
    return f"Los hooks no correrán. Instale Python 3.11 o mayor{paquetes_de_linux}."


def unirse(ruta: str) -> int:
    """Anota el repositorio y dice qué proyectos esperan su carpeta en esta máquina.
    Si la máquina ya tiene principal, lo suma como otra organización."""
    archivo, repositorio = maquina.ruta(), maquina.expandir(ruta)
    principal = maquina.leer(archivo).get("central")
    if principal and maquina.expandir(principal) != repositorio:
        maquina.sumar_organizacion(repositorio, archivo)
        central = maquina.expandir(principal)
        print(f"join: esta máquina suma la organización {maquina.nombre_de_organizacion(repositorio)} "
              f"({repositorio}) junto a la principal, {central} (en {archivo}).")
    else:
        maquina.unir(repositorio, archivo)
        central = repositorio
        print(f"join: esta máquina usa {central} (en {archivo}).")
    sin_destino = config.cargar(central, maquina.leer())["sin_destino"]
    if sin_destino:
        print(f"Proyectos sin carpeta en esta máquina: {', '.join(sin_destino)}.")
        print("En la carpeta de cada proyecto que tenga clonado, corra `devkit add`; "
              "si se llama distinto que el proyecto, con --nombre <proyecto>.")
    print("Luego traiga la configuración con `devkit apply global` y `devkit apply <proyecto>`.")
    return 0


def carpeta_de(ruta: str) -> Path:
    carpeta = maquina.expandir(ruta)
    if not carpeta.is_dir():
        raise DevkitError(f"{carpeta} no es una carpeta.")
    return carpeta


def propuesta_impresa(contexto: config.Contexto, carpeta: Path) -> deteccion.Propuesta | None:
    """Dice qué detecta en la carpeta y devuelve la propuesta, o nada."""
    detectadas = deteccion.reglas_detectadas(contexto, carpeta)
    if not detectadas:
        print(f"{carpeta.name}: no detecta ninguna regla de la biblioteca.")
        return None
    lista = ", ".join(detectadas[:-1]) + f" y {detectadas[-1]}" if len(detectadas) > 1 else detectadas[0]
    print(f"{carpeta.name}: detecta {lista}.")
    return deteccion.propuesta(contexto, detectadas)


def entrada_de(propuesta: deteccion.Propuesta | None, modo: str = "privado") -> dict[str, Any]:
    entrada: dict[str, Any] = {"modo": modo}
    if propuesta and propuesta.perfil:
        entrada["extends"] = [propuesta.perfil]
    if propuesta and propuesta.mas:
        entrada["mas"] = propuesta.mas
    return entrada


def detectar(configuracion: dict[str, Any], ruta: str) -> int:
    """Propone la entrada de `devkit.toml` del proyecto según sus archivos."""
    carpeta = carpeta_de(ruta)
    propuesta = propuesta_impresa(configuracion["contexto"], carpeta)
    if propuesta is None:
        return 1
    print("Entrada propuesta para devkit.toml:\n")
    print(alta.bloque(carpeta.name, entrada_de(propuesta)), end="")
    return 0


def anotar_declarado(configuracion: dict[str, Any], nombre: str, carpeta: Path,
                     argumentos: argparse.Namespace) -> int:
    """Un proyecto ya declarado solo anota su carpeta en esta máquina."""
    declaracion = config.carpeta_del_proyecto(configuracion, nombre).parent.parent / config.CONFIGURACION
    opciones = [f"--{opcion}" for opcion in ("perfil", "mas", "modo") if getattr(argumentos, opcion)]
    indicada = configuracion["por_organizacion"].get(argumentos.organizacion, {})
    if argumentos.organizacion and indicada.get("raiz") != declaracion.parent:
        opciones.append("--organizacion")
    if opciones:
        raise DevkitError(f"{nombre} ya está declarado en {declaracion}. Para cambiar su declaración, "
                          f"edite ese archivo; para solo anotar su carpeta, corra `devkit add` sin "
                          f"{' ni '.join(opciones)}.")
    if not alta.exigir_destino_libre(nombre, carpeta):
        print(f"add: la carpeta {carpeta} de {nombre} ya está anotada en {maquina.ruta()}.")
        return 0
    maquina.anotar(maquina.ruta(), "destinos", nombre, carpeta.as_posix())
    print(f"add: {nombre} ya está declarado en {declaracion}; su carpeta queda anotada en {maquina.ruta()}.")
    print(f"Luego `devkit apply {nombre}` copia sus reglas.")
    return 0


def preguntar_organizacion(nombre: str, opciones: list[str]) -> str:
    """La organización que responde quien está en una terminal, por número o nombre."""
    sin_terminal = (f"Esta máquina tiene varias organizaciones. Indique en cuál declarar {nombre} con "
                    f"--organizacion: {', '.join(opciones)}. Nada se escribió.")
    if not sys.stdin.isatty():
        raise DevkitError(sin_terminal)
    lista = ", ".join(f"{numero}) {opcion}" for numero, opcion in enumerate(opciones, 1))
    try:
        respuesta = input(f"¿En qué organización declara {nombre}? {lista}: ").strip()
    except EOFError:
        # En Windows el dispositivo nulo dice ser una terminal y no responde.
        raise DevkitError(f"\n{sin_terminal}") from None
    if respuesta.isdigit() and 1 <= int(respuesta) <= len(opciones):
        return opciones[int(respuesta) - 1]
    return respuesta


def organizacion_elegida(configuracion: dict[str, Any], nombre: str, indicada: str | None) -> dict[str, Any]:
    """La organización donde se declara el proyecto.

    Es la indicada, la única de la máquina o la que se responde en la terminal.
    """
    cargadas = configuracion["por_organizacion"]
    if indicada is None and len(cargadas) > 1:
        indicada = preguntar_organizacion(nombre, list(cargadas))
    if indicada is None:
        return cast(dict[str, Any], next(iter(cargadas.values())))
    return organizacion_por_nombre(configuracion, indicada)


def organizacion_por_nombre(configuracion: dict[str, Any], nombre: str) -> dict[str, Any]:
    """La organización de la máquina con ese nombre, o un error que lista las que hay."""
    cargadas = configuracion["por_organizacion"]
    if nombre not in cargadas:
        raise DevkitError(f"La organización «{nombre}» no está en esta máquina. Elija una de "
                          f"{', '.join(cargadas)}. Nada se escribió.")
    return cast(dict[str, Any], cargadas[nombre])


def agregar(configuracion: dict[str, Any], argumentos: argparse.Namespace) -> int:
    """Declara el proyecto con lo indicado o, si no se indica nada, con lo detectado."""
    carpeta = carpeta_de(argumentos.ruta)
    nombre = argumentos.nombre or carpeta.name
    alta.exigir_nombre_valido(nombre)
    if nombre in configuracion["proyectos"]:
        return anotar_declarado(configuracion, nombre, carpeta, argumentos)
    configuracion = organizacion_elegida(configuracion, nombre, argumentos.organizacion)
    contexto, central = configuracion["contexto"], configuracion["raiz"]
    configuracion = {**configuracion, "carpetas": {**configuracion["carpetas"],
                                                   nombre: central / "projects" / nombre}}
    propuesta: deteccion.Propuesta | None = deteccion.Propuesta(argumentos.perfil, sorted(argumentos.mas))
    if not (argumentos.perfil or argumentos.mas):
        propuesta = propuesta_impresa(contexto, carpeta)
    entrada = entrada_de(propuesta, argumentos.modo or "privado")
    alta.exigir_piezas(contexto, entrada.get("extends", [None])[0], entrada.get("mas", []))
    alta.exigir_entrada_aceptada(configuracion, nombre, entrada)
    falta_anotar = alta.exigir_destino_libre(nombre, carpeta)
    # Lo propio del proyecto se guarda como en `save`; la plantilla solo
    # entra si no queda un CLAUDE.md guardado.
    propia = alta.tiene_configuracion(carpeta)
    if propia:
        con_el_proyecto = {**configuracion, "proyectos": {
            **configuracion["proyectos"], nombre: {**entrada, "destino": carpeta.as_posix()}}}
        exigir_packs_editables(con_el_proyecto, nombre)
        sincronizar("save", nombre, con_el_proyecto)
    de_plantilla = alta.copiar_plantilla(central, nombre)
    if propia:
        print(f"add: {carpeta} ya tiene CLAUDE.md o .claude/; se guarda lo suyo"
              + (" y su CLAUDE.md parte de la plantilla." if de_plantilla else " en lugar de la plantilla."))
    if de_plantilla and not de_plantilla.is_relative_to(central):
        print(f"add: {nombre} parte de la plantilla de CLAUDE.md que trae devkit, porque {central.name} "
              f"no tiene {alta.PLANTILLA.as_posix()}.")
    alta.declarar(central, nombre, entrada)
    if falta_anotar:
        maquina.anotar(maquina.ruta(), "destinos", nombre, carpeta.as_posix())
    reglas = "sin reglas de la biblioteca" if len(entrada) == 1 else "con " + " y ".join(
        f"{clave} {json.dumps(entrada[clave])}" for clave in ("extends", "mas") if clave in entrada)
    print(f"add: {nombre} queda en {central / config.CONFIGURACION}, {reglas}.")
    print(f"Su carpeta queda anotada en {maquina.ruta()}.")
    print(f"Luego `devkit apply {nombre}` copia sus reglas y `devkit check {nombre}` las valida.")
    return 0


def iniciar(ruta: str) -> int:
    """Crea el repositorio con git y lo anota en esta máquina."""
    repositorio, packs = maquina.expandir(ruta), inicio.declarados(paquetes.registrados())
    inicio.crear(repositorio, packs)
    subprocess.run(["git", "init", "--quiet", "--initial-branch=main", str(repositorio)], check=True)
    print(f"init: {repositorio} lleva devkit.toml, la plantilla de proyecto, la CI, CODEOWNERS y el README.")
    print(f"Packs declarados en paquetes: {', '.join(packs) or 'ninguno'}.")
    if inicio.PACK_CON_PLANTILLA not in packs:
        print("global/ trae una regla de ejemplo; reemplácela por las reglas de la organización.")
    print("Faltan la licencia, quien aprueba en .github/CODEOWNERS, el primer commit y el remoto en GitHub.")
    return unirse(str(repositorio))


def main(argv: list[str] | None = None) -> int:
    """Sale con 0 si todo está en orden, 1 si hay diferencias o hallazgos y
    2 ante un error, como argparse con un uso incorrecto."""
    for salida in (sys.stdout, sys.stderr):
        if hasattr(salida, "reconfigure"):
            salida.reconfigure(encoding="utf-8")
    parser = construir_parser()
    argumentos = parser.parse_args(argv)
    if argumentos.verbo is None:
        parser.print_help()
        return 0
    try:
        return ejecutar_verbo(argumentos)
    except DevkitError as error:
        print(error, file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nInterrumpido; nada más se escribió.", file=sys.stderr)
        return 130
    except Exception:
        traceback.print_exc()
        return 2


def ejecutar_verbo(argumentos: argparse.Namespace) -> int:
    verbo = argumentos.verbo
    if verbo == "doctor":
        return doctor(argumentos.central)
    if verbo == "join":
        return unirse(argumentos.ruta)
    if verbo == "init":
        return iniciar(argumentos.ruta)
    datos_de_maquina = maquina.leer()
    central = maquina.ubicar_central(datos_de_maquina, Path.cwd(), argumentos.central)
    configuracion = config.cargar(central, datos_de_maquina)
    if verbo == "detect":
        elegida = (organizacion_por_nombre(configuracion, argumentos.organizacion) if argumentos.organizacion
                   else config.cargadas(configuracion)[0])
        return detectar(elegida, argumentos.ruta)
    if verbo == "add":
        return agregar(configuracion, argumentos)
    if getattr(argumentos, "objetivo", None) == ".":
        argumentos.objetivo = proyecto_de_la_carpeta(configuracion, Path.cwd())
    if verbo == "test":
        if argumentos.objetivo in ("todo", "global"):
            raise DevkitError("test pide un proyecto.")
        objetivos(configuracion, argumentos.objetivo)
        return probar(configuracion, argumentos.objetivo, argumentos.opciones)
    if verbo == "check":
        # El bloqueo desfasado no detiene a apply, que es quien lo corrige.
        revisados = biblioteca.revisar(configuracion) + biblioteca.bloqueos_desfasados(configuracion)
        generales = biblioteca.generales(revisados, configuracion["proyectos"])
        if generales:
            print("configuración:")
            for error in generales:
                print(f"  ERROR  {error}")
        # Sin las claves que exige [global], los agentes no tienen qué validar.
        if any(clave not in organizacion["global"] for organizacion in config.cargadas(configuracion)
               for clave in esquema.cargar("devkit")["properties"]["global"]["required"]):
            return 1
        proyectos = [t for t in objetivos(configuracion, argumentos.objetivo) if t != "global"]
        proyectos += configuracion["sin_destino"] if argumentos.objetivo == "todo" else []
        # Valida todos; un generador cortaría en el primero que falla.
        fallidos = [validar_bases(configuracion)] if argumentos.objetivo in ("todo", "global") else []
        fallidos += [validar(configuracion, p, revisados) for p in proyectos]
        return 1 if any(fallidos) or generales else 0
    exigir_configuracion_valida(configuracion, argumentos.objetivo)
    exigir_destinos(configuracion, argumentos.objetivo, verbo)
    if verbo == "status":
        return estado(argumentos.objetivo, configuracion)
    if verbo == "plan":
        return planificar(argumentos.objetivo, configuracion)
    if verbo == "apply":
        if argumentos.pr:
            return aplicar_con_pr(argumentos.objetivo, configuracion)
        return aplicar(argumentos.objetivo, configuracion, argumentos.si)
    if argumentos.pr:
        if argumentos.objetivo in ("todo", "global"):
            raise DevkitError("save --pr pide un proyecto.")
        exigir_packs_editables(configuracion, argumentos.objetivo)
        return propuesta.proponer(config.organizacion_de(configuracion, argumentos.objetivo), argumentos.objetivo,
                                  lambda en_copia: sincronizar(verbo, argumentos.objetivo, en_copia))
    return guardar(argumentos.objetivo, configuracion, argumentos.si)
