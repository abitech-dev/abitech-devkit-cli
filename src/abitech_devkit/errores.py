"""El error que el usuario puede corregir.

`devkit` lo imprime en stderr y sale con 2, para no confundirlo con el 1
de «hay diferencias» de `status`, `plan`, `check` o `test`.
"""


class DevkitError(Exception):
    """Configuración, destino o entorno que impiden seguir; el mensaje dice cómo corregirlo."""
