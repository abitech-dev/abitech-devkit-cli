"""Pack de devkit con la base, la biblioteca, los perfiles y lo de cada agente."""

from pathlib import Path

from abitech_devkit_pack.revision import revisar_regla

NOMBRE = "estandar"
API_VERSION = 1
RAIZ = Path(__file__).resolve().parent

__all__ = ["API_VERSION", "NOMBRE", "RAIZ", "revisar_regla"]
