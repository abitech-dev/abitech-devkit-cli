"""Crea el repositorio de configuración de una organización nueva."""

from datetime import date
from importlib.metadata import EntryPoint
from pathlib import Path

from abitech_devkit import DISTRIBUCION, __version__, config, maquina
from abitech_devkit.errores import DevkitError

PLANTILLA = Path(__file__).resolve().parent / "plantilla"
# Con su nombre real, `.gitignore` y `.gitattributes` regirían esta carpeta.
PREFIJO_OCULTO = "dot-"
# Su plantilla nombra las rutas de su base; con otro pack o sin ninguno, la
# base empieza con una regla de ejemplo en global/.
PACK_CON_PLANTILLA = "estandar"


def declarados(instalados: dict[str, EntryPoint]) -> dict[str, EntryPoint]:
    """Los packs que declara el repositorio nuevo."""
    if PACK_CON_PLANTILLA in instalados:
        return {PACK_CON_PLANTILLA: instalados[PACK_CON_PLANTILLA]}
    return dict(sorted(instalados.items()))


def destino_de(origen: Path, raiz: Path, repositorio: Path) -> Path:
    partes = origen.relative_to(raiz).parts
    return repositorio.joinpath(*("." + p.removeprefix(PREFIJO_OCULTO) if p.startswith(PREFIJO_OCULTO) else p
                                  for p in partes))


def crear(repositorio: Path, packs: dict[str, EntryPoint]) -> None:
    """Escribe la plantilla con el nombre de la carpeta, los packs y sus versiones."""
    if repositorio.exists() and any(repositorio.iterdir()):
        raise DevkitError(f"{repositorio} no está vacía. init crea el repositorio en una carpeta nueva.")
    fijados = [f"{punto.dist.name}=={punto.dist.version}" for punto in packs.values() if punto.dist]
    variante = PACK_CON_PLANTILLA if PACK_CON_PLANTILLA in packs else "minima"
    # Van primero porque su texto también lleva las marcas generales.
    secciones = {f"__{parte.stem.upper()}__": parte.read_text(encoding="utf-8").removesuffix("\n")
                 for parte in (PLANTILLA / "readme" / variante).glob("*.md")}
    marcas = {
        **secciones,
        "__REPOSITORIO__": repositorio.name,
        "__ORGANIZACION__": maquina.nombre_de_organizacion(repositorio),
        "__ANIO__": str(date.today().year),
        "__PAQUETES__": config.valor_toml(list(packs)),
        "__REQUISITOS__": "\n".join([f"{DISTRIBUCION}=={__version__}", *fijados]),
    }
    for raiz in (PLANTILLA / "comun", PLANTILLA / variante):
        for origen in sorted(p for p in raiz.rglob("*") if p.is_file()):
            texto = origen.read_text(encoding="utf-8")
            for marca, valor in marcas.items():
                texto = texto.replace(marca, valor)
            destino = destino_de(origen, raiz, repositorio)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(texto.encode("utf-8"))
