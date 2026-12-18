"""El error que el usuario puede corregir.

`devkit` lo imprime en stderr y sale con 2, para no confundirlo con el 1
de «hay diferencias» de `status`, `plan`, `check` o `test`.
"""

import json
import re
import tomllib
from pathlib import Path
from typing import Any

# Hasta Python 3.13 la línea y la columna solo vienen en el texto del error.
UBICACION_EN_TOML = re.compile(r"(?P<motivo>.*) \(at line (?P<linea>\d+), column (?P<columna>\d+)\)", re.DOTALL)
PISTA_DE_BARRAS = 'Si es una ruta de Windows, escríbala con barras «/», como "C:/dev/proyecto".'
PISTA_GENERAL = "Corríjalo y vuelva a intentarlo."


class DevkitError(Exception):
    """Configuración, destino o entorno que impiden seguir; el mensaje dice cómo corregirlo."""


def sin_bom(texto: str) -> str:
    """El texto sin la marca BOM que antepone un editor en Windows."""
    return texto.removeprefix("\ufeff")


def datos_de_toml(texto: str, archivo: Path) -> dict[str, Any]:
    """El TOML de `archivo`; si está mal escrito, un DevkitError con su posición."""
    texto = sin_bom(texto)
    try:
        return tomllib.loads(texto)
    except tomllib.TOMLDecodeError as error:
        ubicacion = UBICACION_EN_TOML.fullmatch(str(error))
        if not ubicacion:
            raise DevkitError(f"{archivo}: TOML mal escrito ({error}). {PISTA_GENERAL}") from None
        raise DevkitError(mal_escrito(archivo, "TOML", texto, int(ubicacion["linea"]),
                                      int(ubicacion["columna"]), ubicacion["motivo"])) from None


def datos_de_json(texto: str, archivo: Path) -> Any:
    """El JSON de `archivo`; si está mal escrito, un DevkitError con su posición."""
    texto = sin_bom(texto)
    try:
        return json.loads(texto)
    except json.JSONDecodeError as error:
        raise DevkitError(mal_escrito(archivo, "JSON", texto, error.lineno, error.colno, error.msg)) from None


def mal_escrito(archivo: Path, formato: str, texto: str, linea: int, columna: int, motivo: str) -> str:
    renglones = texto.splitlines()
    renglon = renglones[linea - 1] if linea <= len(renglones) else ""
    pista = PISTA_DE_BARRAS if "\\" in renglon else PISTA_GENERAL
    return f"{archivo}: {formato} mal escrito en la línea {linea}, columna {columna} ({motivo}). {pista}"
