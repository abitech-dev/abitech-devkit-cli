"""Mide cuánto de sus reglas carga Claude Code al tocar cada muestra.

Compara, en cada proyecto con `muestras`, las reglas que cargan por `paths`
con un solo `CLAUDE.md` que lo lleve todo. Se corre desde cualquier carpeta.

    uv run python packages/pack/scripts/medir_contexto.py
"""

import io
import statistics
import sys
from contextlib import redirect_stdout
from dataclasses import dataclass
from pathlib import Path

from abitech_devkit import config, maquina
from abitech_devkit.adaptadores import claude
from abitech_devkit.adaptadores import validador_claude as validador


@dataclass(frozen=True)
class Muestra:
    proyecto: str
    cargado: int
    todo: int


def muestras_de(configuracion: dict) -> list[Muestra]:
    """Una fila por muestra de cada proyecto clonado en esta máquina."""
    filas = []
    for etiqueta, proyecto in configuracion["proyectos"].items():
        raiz = maquina.expandir(proyecto.get("destino", ""))
        if not proyecto.get("muestras") or not proyecto.get("destino") or not raiz.exists():
            continue
        organizacion = config.organizacion_de(configuracion, etiqueta)
        base = claude.base_de_la_maquina(organizacion)
        reglas, fijas = validador.cargables(raiz, base, claude.home_global(organizacion), validador.excluidos_de(raiz))
        todo = sum(r.stat().st_size for r in reglas + fijas)
        for muestra in proyecto["muestras"]:
            cargadas = validador.cargadas_al_tocar(muestra, reglas, fijas)
            filas.append(Muestra(etiqueta, sum(r.stat().st_size for r in cargadas), todo))
    return filas


def resumir(filas: list[Muestra]) -> dict[str, float]:
    """Proporción cargada en total, por muestra y en tokens, frente a todo siempre."""
    proporciones = [f.cargado / f.todo for f in filas]
    return {
        "proyectos": len({f.proyecto for f in filas}),
        "muestras": len(filas),
        "cargado": sum(f.cargado for f in filas) / sum(f.todo for f in filas),
        "minimo": min(proporciones),
        "maximo": max(proporciones),
        "tokens": statistics.median(f.cargado for f in filas) / validador.CARACTERES_POR_TOKEN,
        "tokens_todo": statistics.median(f.todo for f in filas) / validador.CARACTERES_POR_TOKEN,
    }


def main() -> int:
    datos = maquina.leer()
    with redirect_stdout(io.StringIO()):
        configuracion = config.cargar(maquina.ubicar_central(datos, Path.cwd()), datos)
    filas = muestras_de(configuracion)
    if not filas:
        print("Ningún proyecto clonado declara muestras.")
        return 1
    r = resumir(filas)
    print(f"{r['proyectos']:.0f} proyectos, {r['muestras']:.0f} muestras")
    print(f"carga {r['cargado']:.1%} de las reglas; ahorro {1 - r['cargado']:.1%} frente a todo siempre")
    print(f"por muestra, de {r['minimo']:.1%} a {r['maximo']:.1%}")
    print(f"mediana {r['tokens'] / 1000:.1f}k tokens frente a {r['tokens_todo'] / 1000:.1f}k")
    return 0


if __name__ == "__main__":
    sys.exit(main())
