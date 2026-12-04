"""Comando `devkit`: sincroniza la configuración de los agentes de IA.

Cada agente solo carga lo que existe en su destino: una regla enlazada
desde fuera no se carga. Por eso cada destino (la carpeta global del agente
y cada proyecto) lleva una copia, y el repositorio central guarda la
versión de cada uno. El núcleo resuelve qué lleva cada destino y cada
adaptador lo escribe en el formato de su agente.
"""

import argparse
import platform
import shutil
import subprocess
import sys
from pathlib import Path

from abitech_devkit import __version__, adaptadores, config, maquina, plan
from abitech_devkit.adaptadores import claude

# Verbo en inglés, alias en español y acción que entienden los adaptadores.
VERBOS = {
    "status": ("estado", "diferencias entre el repositorio y cada destino"),
    "plan": ("planificar", "lo que apply crearía, cambiaría o borraría, sin escribir"),
    "pull": ("guardar", "trae lo editado en el destino al repositorio"),
    "apply": ("restaurar", "copia la versión guardada al destino"),
    "check": ("validar", "validador y costo de contexto de cada proyecto"),
    "test": ("probar", "casos de comportamiento de un proyecto"),
}
PYTHON_MINIMO = (3, 11)


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="devkit", description=__doc__.splitlines()[0])
    parser.add_argument("--version", action="version", version=f"devkit {__version__}")
    parser.add_argument("--central", help="ruta del repositorio central; pisa la de machine.toml")
    verbos = parser.add_subparsers(dest="verbo", required=True, metavar="verbo")
    for verbo, (alias, ayuda) in VERBOS.items():
        sub = verbos.add_parser(verbo, aliases=[alias], help=f"{ayuda} (alias: {alias})")
        if verbo == "test":
            sub.add_argument("objetivo", help="proyecto")
            sub.add_argument("opciones", nargs=argparse.REMAINDER, help="se pasan al probador")
        else:
            sub.add_argument("objetivo", nargs="?", default="todo", help="global, un proyecto o todo")
    verbos.add_parser("doctor", help="versiones y rutas que necesita el motor")
    return parser


def verbo_canonico(nombre: str) -> str:
    return next((v for v, (alias, _) in VERBOS.items() if nombre in (v, alias)), nombre)


def objetivos(configuracion: dict, nombre: str) -> list[str]:
    sin_destino = configuracion.get("sin_destino", [])
    todos = ["global", *[p for p in configuracion["projects"] if p not in sin_destino]]
    elegidos = [t for t in todos if nombre in ("todo", t)]
    if not elegidos:
        if nombre in sin_destino:
            sys.exit(f"{nombre} no tiene destino en esta máquina: añádalo en {maquina.ruta()} bajo [destinos].")
        sys.exit(f"Destino desconocido: {nombre}. Opciones: todo, " + ", ".join(todos))
    return elegidos


def imprimir_avisos(configuracion: dict, etiqueta: str) -> None:
    for aviso in adaptadores.avisos(configuracion, etiqueta):
        print(f"  aviso: {aviso}")


def planificar(nombre: str, configuracion: dict) -> int:
    """Muestra el plan de cada destino; devuelve 1 si alguno tiene cambios."""
    hay_cambios = False
    for etiqueta in objetivos(configuracion, nombre):
        cambios, destino = plan.calcular(configuracion, etiqueta), plan.destino_de(configuracion, etiqueta)
        print(f"{etiqueta}: {f'{len(cambios)} cambios' if cambios else 'sin cambios'}")
        for operacion, ruta in cambios:
            print(f"  {operacion}: {plan.mostrada(ruta, destino)}")
        imprimir_avisos(configuracion, etiqueta)
        hay_cambios = hay_cambios or bool(cambios)
    return 1 if hay_cambios else 0


def sincronizar(verbo: str, nombre: str, configuracion: dict) -> int:
    if verbo == "apply":
        for etiqueta in objetivos(configuracion, nombre):
            plan.restaurar(configuracion, etiqueta)
            imprimir_avisos(configuracion, etiqueta)
        return 0
    accion = VERBOS[verbo][0]
    quedan = [adaptadores.modulo(agente).ejecutar(accion, etiqueta, configuracion)
              for etiqueta in objetivos(configuracion, nombre) for agente in adaptadores.activos(configuracion, etiqueta)]
    return 1 if any(quedan) else 0


def version_de(programa: str) -> str:
    ruta = shutil.which(programa)
    if not ruta:
        return "no instalado"
    salida = subprocess.run([ruta, "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (salida.stdout or salida.stderr).strip().splitlines()[0] if salida.returncode == 0 else ruta


def doctor(indicada: str | None) -> int:
    """Lo que el motor necesita en esta máquina, una línea por pieza."""
    fallos = 0
    python = ".".join(map(str, sys.version_info[:3]))
    vigente = sys.version_info >= PYTHON_MINIMO
    fallos += not vigente
    print(f"python   {python} {'ok' if vigente else 'pide 3.11 o mayor'} ({platform.system()})")
    archivo = maquina.ruta()
    print(f"máquina  {archivo} {'ok' if archivo.exists() else '(no existe; se usan las rutas de devkit.json)'}")
    try:
        central = maquina.ubicar_central(maquina.leer(), Path.cwd(), indicada)
        print(f"central  {central} ok")
    except SystemExit as error:
        fallos += 1
        print(f"central  {error}")
    for programa in ("git", "claude", "uv"):
        print(f"{programa:<8} {version_de(programa)}")
    fallos += not shutil.which("git")
    return 1 if fallos else 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argumentos = construir_parser().parse_args(argv)
    verbo = verbo_canonico(argumentos.verbo)
    if verbo == "doctor":
        return doctor(argumentos.central)
    datos_de_maquina = maquina.leer()
    config.fijar_raiz(maquina.ubicar_central(datos_de_maquina, Path.cwd(), argumentos.central))
    configuracion = config.cargar(datos_de_maquina)
    if verbo == "test":
        if argumentos.objetivo in ("todo", "global"):
            sys.exit("test pide un proyecto.")
        objetivos(configuracion, argumentos.objetivo)
        return 1 if claude.probar(configuracion, argumentos.objetivo, argumentos.opciones) else 0
    if verbo == "check":
        proyectos = [t for t in objetivos(configuracion, argumentos.objetivo) if t != "global"]
        return 1 if any([claude.validar(configuracion, p) for p in proyectos]) else 0
    if verbo == "plan":
        return planificar(argumentos.objetivo, configuracion)
    return sincronizar(verbo, argumentos.objetivo, configuracion)
