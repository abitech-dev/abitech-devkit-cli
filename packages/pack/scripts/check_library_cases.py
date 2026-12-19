"""Prueba cada caso de la biblioteca en un proyecto aislado, con y sin su regla.

Un caso vale si la sesión cumple con la regla y no sin ella. La regla carga
por `paths`, así que el caso trae sus `archivos` y su prompt manda leer uno.

    python check_library_cases.py [--solo tech/react] [--muestras 5]
                                  [--modelo haiku] [--paralelo 4] [--cajas RUTA]

Las sesiones no cargan la configuración de usuario. Las cajas van fuera de la
carpeta del usuario, porque Claude Code sube de carpeta en carpeta y leería
las reglas de `~/.claude`.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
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


def dentro_del_usuario(cajas: Path) -> bool:
    return cajas.resolve().is_relative_to(Path.home().resolve())


def correr(caso: dict, muestras: int, modelo: str, cajas: Path) -> tuple[str, int, int, list[str], float]:
    aciertos, ejemplos, costo = {}, [], 0.0
    for con_la_regla in (True, False):
        caja = Path(tempfile.mkdtemp(prefix="caso-", dir=cajas))
        try:
            armar_caja(caja, caso, con_la_regla)
            respuestas = [comportamiento.responder(caja, caso["prompt"], modelo, aislada=True) for _ in range(muestras)]
        finally:
            # En Windows la sesión puede tener aún un archivo abierto.
            shutil.rmtree(caja, ignore_errors=True)
        costo += sum(r.costo_usd for r in respuestas)
        resultados = [comportamiento.fallos(caso, r.texto) for r in respuestas]
        aciertos[con_la_regla] = sum(not f for f in resultados)
        etiqueta = "con" if con_la_regla else "sin"
        ejemplos += [f"{etiqueta}: {'; '.join(f) or 'cumple'} | {r.texto[:140]!r}"
                     for r, f in zip(respuestas, resultados, strict=True)]
    return veredicto(aciertos[True], aciertos[False], muestras), aciertos[True], aciertos[False], ejemplos, costo


def main() -> int:
    modelo, argumentos = comportamiento.opcion(sys.argv[1:], "--modelo", "haiku")
    # Con 3 muestras, un solo acierto cambia el veredicto.
    muestras, argumentos = comportamiento.opcion(argumentos, "--muestras", "5")
    solo, argumentos = comportamiento.opcion(argumentos, "--solo", None)
    paralelo, argumentos = comportamiento.opcion(argumentos, "--paralelo", "4")
    cajas, argumentos = comportamiento.opcion(argumentos, "--cajas", tempfile.gettempdir())
    lista, muestras, cajas = comportamiento.filtrar(casos(), solo), int(muestras), Path(cajas)
    if not lista:
        print("Sin casos.")
        return 1
    if dentro_del_usuario(cajas):
        print(f"{cajas} queda dentro de la carpeta del usuario; elija otra con --cajas.")
        return 2
    cajas.mkdir(parents=True, exist_ok=True)
    inicio = time.monotonic()
    with ThreadPoolExecutor(max_workers=int(paralelo)) as grupo:
        resultados = list(grupo.map(lambda caso: correr(caso, muestras, modelo, cajas), lista))
    minutos = (time.monotonic() - inicio) / 60
    malos = 0
    for caso, (estado, con, sin, ejemplos, _) in zip(lista, resultados, strict=True):
        malos += estado != "PASA"
        print(f"{estado:13}  {caso['regla']}: {caso['nombre']} (con {con}/{muestras}, sin {sin}/{muestras})")
        for ejemplo in ejemplos if estado != "PASA" else []:
            print(f"               {ejemplo}")
    con_total, sin_total = sum(r[1] for r in resultados), sum(r[2] for r in resultados)
    sesiones, costo = len(lista) * muestras * 2, sum(r[4] for r in resultados)
    print(f"\n{len(lista) - malos} de {len(lista)} casos pasan y distinguen su regla ({modelo})")
    print(f"cumplen con la regla {con_total} de {sesiones // 2}; sin ella, {sin_total} de {sesiones // 2}")
    print(f"{sesiones} sesiones en {minutos:.0f} min; costo estimado US$ {costo:.2f}")
    return 1 if malos else 0


if __name__ == "__main__":
    sys.exit(main())
