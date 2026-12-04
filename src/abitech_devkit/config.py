"""Rutas del repositorio central y lectura de `devkit.json`.

El motor no vive dentro del repositorio central: la CLI lo ubica y llama a
`fijar_raiz()` antes de leer nada.
"""

import json
import os
from pathlib import Path

from abitech_devkit import maquina as maquina_local

RAIZ = CONFIGURACION = GLOBAL = BIBLIOTECA = PERFILES = AGENTES = Path()
CLAVES_DE_PROYECTO = {"destino", "modo", "extends", "practicas", "mas", "menos", "muestras", "agentes"}
CLAVES_DE_PERFIL = {"$schema", "extends", "reglas", "skills", "practicas"}
# Lo que pesan las reglas al tocar una muestra; pasarlo es error (core/08).
TOPE_DE_TOKENS = 20_000


def fijar_raiz(raiz: Path) -> None:
    global RAIZ, CONFIGURACION, GLOBAL, BIBLIOTECA, PERFILES, AGENTES
    RAIZ = raiz.resolve()
    CONFIGURACION = RAIZ / "devkit.json"
    GLOBAL = RAIZ / "global"
    BIBLIOTECA = RAIZ / "library"
    PERFILES = RAIZ / "profiles"
    # Lo propio de cada agente (ajustes, subagentes), una carpeta por agente.
    AGENTES = RAIZ / "agents"


fijar_raiz(Path.cwd())


def cargar(maquina: dict | None = None) -> dict:
    """`devkit.json` con los proyectos de cada organización y las rutas de esta máquina."""
    maquina = maquina or {}
    configuracion = json.loads(CONFIGURACION.read_text(encoding="utf-8"))
    carpetas = {etiqueta: RAIZ / "projects" / etiqueta for etiqueta in configuracion["projects"]}
    organizaciones = {**configuracion.get("organizaciones", {}), **maquina.get("organizaciones", {})}
    for nombre, ruta in organizaciones.items():
        raiz = (RAIZ / ruta).resolve()
        if not (raiz / "devkit.json").exists():
            print(f"organización {nombre}: no está en {raiz}; se omite.")
            continue
        for etiqueta, entrada in leer_json(raiz / "devkit.json").get("projects", {}).items():
            if etiqueta in configuracion["projects"]:
                raise SystemExit(f"Proyecto repetido: {etiqueta} (organización {nombre})")
            configuracion["projects"][etiqueta] = entrada
            carpetas[etiqueta] = raiz / "projects" / etiqueta
    configuracion["carpetas"] = carpetas
    configuracion["sin_destino"] = maquina_local.aplicar(configuracion, maquina)
    return configuracion


def carpeta_del_proyecto(configuracion: dict, etiqueta: str) -> Path:
    """Dónde se guarda el proyecto: el repositorio de su organización."""
    return configuracion.get("carpetas", {}).get(etiqueta, RAIZ / "projects" / etiqueta)


def expandir(ruta: str) -> Path:
    return Path(os.path.expanduser(ruta)).resolve()


def leer_json(ruta: Path) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}


def escribir_json(ruta: Path, datos: dict) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
