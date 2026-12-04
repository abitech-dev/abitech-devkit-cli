"""Motor de devkit: núcleo neutro y un adaptador por agente de IA."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("abitechdev-devkit")
except PackageNotFoundError:
    __version__ = "0.0.0"
