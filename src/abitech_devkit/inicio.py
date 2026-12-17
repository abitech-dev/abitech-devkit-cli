"""Crea el repositorio de configuración de una organización nueva."""

from pathlib import Path

from abitech_devkit import __version__, maquina
from abitech_devkit.errores import DevkitError

PLANTILLA = Path(__file__).resolve().parent / "plantilla"
# Con su nombre real, `.gitignore` y `.gitattributes` regirían esta carpeta.
PREFIJO_OCULTO = "dot-"


def destino_de(origen: Path, repositorio: Path) -> Path:
    partes = origen.relative_to(PLANTILLA).parts
    return repositorio.joinpath(*("." + p.removeprefix(PREFIJO_OCULTO) if p.startswith(PREFIJO_OCULTO) else p
                                  for p in partes))


def crear(repositorio: Path) -> None:
    """Escribe la plantilla con el nombre de la carpeta y la versión del motor."""
    if repositorio.exists() and any(repositorio.iterdir()):
        raise DevkitError(f"{repositorio} no está vacía. init crea el repositorio en una carpeta nueva.")
    marcas = {
        "__REPOSITORIO__": repositorio.name,
        "__ORGANIZACION__": maquina.nombre_de_organizacion(repositorio),
        "__VERSION__": __version__,
    }
    for origen in sorted(p for p in PLANTILLA.rglob("*") if p.is_file()):
        texto = origen.read_text(encoding="utf-8")
        for marca, valor in marcas.items():
            texto = texto.replace(marca, valor)
        destino = destino_de(origen, repositorio)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(texto.encode("utf-8"))
