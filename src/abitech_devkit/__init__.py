"""Motor de devkit, con un núcleo neutro y un adaptador por agente de IA."""

from importlib.metadata import PackageNotFoundError, version

DISTRIBUCION = "abitechdev-devkit"

try:
    __version__ = version(DISTRIBUCION)
except PackageNotFoundError:
    __version__ = "0.0.0"
