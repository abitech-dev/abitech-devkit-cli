"""Mide cuánto de sus reglas carga Claude Code al tocar cada muestra.

Da, en cada proyecto con `muestras`, el piso que carga toda sesión y lo que
cargan las reglas por `paths` al tocar cada muestra, frente a un solo
`CLAUDE.md` que lo lleve todo. Se corre desde cualquier carpeta.

    uv run python packages/pack/scripts/medir_contexto.py
"""

import io
import statistics
import sys
from contextlib import redirect_stdout
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from abitech_devkit import config, maquina
from abitech_devkit.adaptadores import claude
from abitech_devkit.adaptadores import validador_claude as validador
from abitech_devkit.fs import leer_texto


@dataclass(frozen=True)
class Muestra:
    proyecto: str
    cargado: int
    todo: int
    piso: int


def piso_de(reglas: list[Path], fijas: list[Path]) -> int:
    """Bytes que carga toda sesión, con las reglas sin `paths` y los `CLAUDE.md`."""
    sin_paths = [r for r in reglas if not validador.patrones_de(validador.leer_frontmatter(leer_texto(r))[0])]
    return sum(r.stat().st_size for r in sin_paths + fijas)


def muestras_de(configuracion: dict[str, Any]) -> list[Muestra]:
    """Una fila por muestra de cada proyecto clonado en esta máquina."""
    filas = []
    for etiqueta, proyecto in configuracion["proyectos"].items():
        raiz = maquina.expandir(proyecto.get("destino", ""))
        if not proyecto.get("muestras") or not proyecto.get("destino") or not raiz.exists():
            continue
        organizacion = config.organizacion_de(configuracion, etiqueta)
        base = claude.base_de_la_maquina(organizacion)
        reglas, fijas = validador.cargables(raiz, base, claude.home_global(organizacion), validador.excluidos_de(raiz))
        todo, piso = sum(r.stat().st_size for r in reglas + fijas), piso_de(reglas, fijas)
        for muestra in proyecto["muestras"]:
            cargadas = validador.cargadas_al_tocar(muestra, reglas, fijas)
            filas.append(Muestra(etiqueta, sum(r.stat().st_size for r in cargadas), todo, piso))
    return filas


def resumir(filas: list[Muestra]) -> dict[str, float]:
    """Proporción cargada en total, por muestra y en tokens, frente a todo siempre."""
    tokens = validador.BYTES_POR_TOKEN
    proporciones = [f.cargado / f.todo for f in filas]
    return {
        "proyectos": len({f.proyecto for f in filas}),
        "muestras": len(filas),
        "cargado": sum(f.cargado for f in filas) / sum(f.todo for f in filas),
        "minimo": min(proporciones),
        "maximo": max(proporciones),
        "tokens_piso": statistics.median(f.piso for f in filas) / tokens,
        "tokens": statistics.median(f.cargado for f in filas) / tokens,
        "tokens_maximo": max(f.cargado for f in filas) / tokens,
        "tokens_todo": statistics.median(f.todo for f in filas) / tokens,
    }


def main() -> int:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    datos = maquina.leer()
    with redirect_stdout(io.StringIO()):
        configuracion = config.cargar(maquina.ubicar_central(datos, Path.cwd()), datos)
    filas = muestras_de(configuracion)
    if not filas:
        print("Ningún proyecto clonado declara muestras.")
        return 1
    r = resumir(filas)
    print(f"{r['proyectos']:.0f} proyectos, {r['muestras']:.0f} muestras")
    print(f"carga {r['cargado']:.1%} de las reglas del proyecto y de la base")
    print(f"por muestra, de {r['minimo']:.1%} a {r['maximo']:.1%}")
    print(f"piso de toda sesión, mediana {r['tokens_piso'] / 1000:.1f}k tokens")
    print(f"al tocar una muestra, mediana {r['tokens'] / 1000:.1f}k tokens y máximo {r['tokens_maximo'] / 1000:.1f}k")
    print(f"todo junto, mediana {r['tokens_todo'] / 1000:.1f}k tokens")
    return 0


if __name__ == "__main__":
    sys.exit(main())
