"""Cuenta cuántas copias de reglas de la biblioteca reparte el motor.

Lee los proyectos declarados en cada organización de esta máquina e imprime
solo totales, sin nombres. Se corre desde cualquier carpeta.

    uv run python packages/pack/scripts/medir_motor.py
"""

import io
import sys
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any

from abitech_devkit import biblioteca, config, maquina


def contar(configuracion: dict[str, Any]) -> dict[str, int]:
    """Proyectos, reglas de la biblioteca distintas y copias que se mantienen."""
    copias: Counter[str] = Counter()
    for etiqueta in configuracion["proyectos"]:
        copias.update(p for p in biblioteca.piezas_de(configuracion, etiqueta) if not p.startswith("skills/"))
    return {
        "organizaciones": len(config.cargadas(configuracion)),
        "proyectos": len(configuracion["proyectos"]),
        "reglas": len(copias),
        "copias": sum(copias.values()),
        "mas_repetida": max(copias.values(), default=0),
    }


def main() -> int:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    datos = maquina.leer()
    with redirect_stdout(io.StringIO()):
        configuracion = config.cargar(maquina.ubicar_central(datos, Path.cwd()), datos)
    r = contar(configuracion)
    print(f"{r['proyectos']} proyectos declarados en {r['organizaciones']} organizaciones")
    print(f"{r['copias']} copias de {r['reglas']} reglas de la biblioteca, desde una sola fuente")
    print(f"la regla más repetida va en {r['mas_repetida']} proyectos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
