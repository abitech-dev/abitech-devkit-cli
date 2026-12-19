"""Prueba cada caso de la biblioteca en un proyecto aislado, con y sin su regla.

Un caso vale si la sesión cumple con la regla y no sin ella. La regla carga
por `paths`, así que el caso trae sus `archivos` y su prompt manda leer uno.

    python check_library_cases.py [--solo tech/react] [--muestras 5]
                                  [--modelo haiku] [--paralelo 4] [--cajas RUTA]
                                  [--uno-por-regla] [--tope-usd 14]

Las sesiones no cargan la configuración de usuario. Las cajas van fuera de la
carpeta del usuario, porque Claude Code sube de carpeta en carpeta y leería
las reglas de `~/.claude`.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from abitech_devkit import config
from abitech_devkit.adaptadores.claude import en_claude
from abitech_devkit.biblioteca import indice
from abitech_devkit.config import leer_json

CONTEXTO = config.Contexto(Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack")
sys.path.insert(0, str(CONTEXTO.raiz / "global/skills/configuring-ai-setup/scripts"))
import check_rule_behavior as comportamiento  # noqa: E402


def requeridas(pieza: str, catalogo: dict, vistas: frozenset[str] = frozenset()) -> set[str]:
    """Lo que la pieza requiere según el catálogo, también de forma indirecta."""
    reunidas = set()
    for otra in catalogo.get(pieza, {}).get("requiere", []):
        if otra not in vistas:
            reunidas |= {otra} | requeridas(otra, catalogo, vistas | {pieza})
    return reunidas


def armar_caja(caja: Path, caso: dict, con_la_regla: bool) -> None:
    """Proyecto mínimo con lo que la regla requiere, sus archivos y, si toca, la regla."""
    mapa, catalogo = indice(CONTEXTO), leer_json(CONTEXTO.biblioteca / "catalog.json")
    propia = caso["regla"]
    piezas = requeridas(propia, catalogo) | ({propia} if con_la_regla else set())
    for pieza in piezas:
        destino = caja / ".claude" / f"{en_claude(pieza)}.md"
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mapa[f"{pieza}.md"], destino)
    for ruta, texto in caso.get("archivos", {}).items():
        archivo = caja / ruta
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_text(texto, encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=caja, check=True)


def veredicto(con: int, sin: int, muestras: int) -> str:
    if not comportamiento.aprueba(con, muestras):
        return "FALLA"
    return "NO DISCRIMINA" if comportamiento.aprueba(sin, muestras) else "PASA"


def casos() -> list[dict]:
    lista = []
    for archivo in sorted(CONTEXTO.biblioteca.rglob("*.cases.json")):
        lista += json.loads(archivo.read_text(encoding="utf-8"))
    return lista


def uno_por_regla(lista: list[dict]) -> list[dict]:
    """El primer caso de cada regla, que no depende de ningún resultado."""
    vistas, elegidos = set(), []
    for caso in lista:
        if caso["regla"] not in vistas:
            vistas.add(caso["regla"])
            elegidos.append(caso)
    return elegidos


class TopeDeGasto(Exception):
    pass


@dataclass
class Gasto:
    """Lo que estima `claude` de cada sesión, sumado entre los hilos."""

    tope_usd: float | None
    total_usd: float = 0.0
    candado: threading.Lock = field(default_factory=threading.Lock)

    def sumar(self, costo_usd: float) -> None:
        with self.candado:
            self.total_usd += costo_usd
            if self.tope_usd is not None and self.total_usd > self.tope_usd:
                raise TopeDeGasto


def dentro_del_usuario(cajas: Path) -> bool:
    return cajas.resolve().is_relative_to(Path.home().resolve())


def correr(caso: dict, muestras: int, modelo: str, cajas: Path, gasto: Gasto) -> tuple[str, int, int, list[str]]:
    aciertos, ejemplos = {}, []
    for con_la_regla in (True, False):
        caja = Path(tempfile.mkdtemp(prefix="caso-", dir=cajas))
        respuestas = []
        try:
            armar_caja(caja, caso, con_la_regla)
            for _ in range(muestras):
                respuestas.append(comportamiento.responder(caja, caso["prompt"], modelo, aislada=True))
                gasto.sumar(respuestas[-1].costo_usd)
        finally:
            # En Windows la sesión puede tener aún un archivo abierto.
            shutil.rmtree(caja, ignore_errors=True)
        resultados = [comportamiento.fallos(caso, r.texto) for r in respuestas]
        aciertos[con_la_regla] = sum(not f for f in resultados)
        etiqueta = "con" if con_la_regla else "sin"
        ejemplos += [f"{etiqueta}: {'; '.join(f) or 'cumple'} | {r.texto[:140]!r}"
                     for r, f in zip(respuestas, resultados, strict=True)]
    return veredicto(aciertos[True], aciertos[False], muestras), aciertos[True], aciertos[False], ejemplos


def main() -> int:
    modelo, argumentos = comportamiento.opcion(sys.argv[1:], "--modelo", "haiku")
    # Con 3 muestras, un solo acierto cambia el veredicto.
    muestras, argumentos = comportamiento.opcion(argumentos, "--muestras", "5")
    solo, argumentos = comportamiento.opcion(argumentos, "--solo", None)
    paralelo, argumentos = comportamiento.opcion(argumentos, "--paralelo", "4")
    cajas, argumentos = comportamiento.opcion(argumentos, "--cajas", tempfile.gettempdir())
    tope, argumentos = comportamiento.opcion(argumentos, "--tope-usd", None)
    lista, muestras, cajas = comportamiento.filtrar(casos(), solo), int(muestras), Path(cajas)
    if "--uno-por-regla" in argumentos:
        lista = uno_por_regla(lista)
    gasto = Gasto(float(tope) if tope else None)
    if not lista:
        print("Sin casos.")
        return 1
    if dentro_del_usuario(cajas):
        print(f"{cajas} queda dentro de la carpeta del usuario; elija otra con --cajas.")
        return 2
    cajas.mkdir(parents=True, exist_ok=True)
    inicio = time.monotonic()
    try:
        with ThreadPoolExecutor(max_workers=int(paralelo)) as grupo:
            resultados = list(grupo.map(lambda caso: correr(caso, muestras, modelo, cajas, gasto), lista))
    except TopeDeGasto:
        print(f"Detenida al pasar el tope de US$ {gasto.tope_usd:.2f}; van US$ {gasto.total_usd:.2f}.")
        return 3
    minutos = (time.monotonic() - inicio) / 60
    malos = 0
    for caso, (estado, con, sin, ejemplos) in zip(lista, resultados, strict=True):
        malos += estado != "PASA"
        print(f"{estado:13}  {caso['regla']}: {caso['nombre']} (con {con}/{muestras}, sin {sin}/{muestras})")
        for ejemplo in ejemplos if estado != "PASA" else []:
            print(f"               {ejemplo}")
    con_total, sin_total = sum(r[1] for r in resultados), sum(r[2] for r in resultados)
    sesiones = len(lista) * muestras * 2
    print(f"\n{len(lista) - malos} de {len(lista)} casos pasan y distinguen su regla ({modelo})")
    print(f"cumplen con la regla {con_total} de {sesiones // 2}; sin ella, {sin_total} de {sesiones // 2}")
    print(f"{sesiones} sesiones en {minutos:.0f} min; costo estimado US$ {gasto.total_usd:.2f}")
    return 1 if malos else 0


if __name__ == "__main__":
    sys.exit(main())
