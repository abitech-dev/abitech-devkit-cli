"""Validación con JSON Schema 2020-12 sin dependencias.

Cubre solo las palabras que usan los esquemas del paquete; una palabra que
no conoce es un error del esquema, no se ignora.
"""

import json
import re
from functools import cache
from importlib import resources
from typing import Any, cast

NOMBRES = ("devkit", "devkit-lock", "perfil", "catalogo")
ANOTACIONES = {"$schema", "$id", "title", "description"}
PALABRAS = ANOTACIONES | {"type", "properties", "additionalProperties", "propertyNames", "required",
                          "items", "pattern", "enum", "const", "uniqueItems", "minItems"}
TIPOS = {"object": (dict, "un objeto"), "array": (list, "una lista"), "string": (str, "un texto"),
         "integer": (int, "un entero"), "boolean": (bool, "un booleano")}


@cache
def cargar(nombre: str) -> dict[str, Any]:
    """El esquema `<nombre>.schema.json` que viaja con el motor."""
    texto = resources.files("abitech_devkit").joinpath(f"esquemas/{nombre}.schema.json").read_text("utf-8")
    return cast(dict[str, Any], json.loads(texto))


def palabras_desconocidas(esquema: dict[str, Any]) -> list[str]:
    """Palabras del esquema, a cualquier profundidad, que el validador no sabe aplicar."""
    halladas = sorted(set(esquema) - PALABRAS)
    hijos = [*esquema.get("properties", {}).values(), esquema.get("items"), esquema.get("additionalProperties"),
             esquema.get("propertyNames")]
    for hijo in hijos:
        if isinstance(hijo, dict):
            halladas += palabras_desconocidas(hijo)
    return halladas


def es_del_tipo(valor: object, tipo: str) -> bool:
    clase = TIPOS[tipo][0]
    return isinstance(valor, clase) and not (clase is int and isinstance(valor, bool))


def validar(valor: object, esquema: dict[str, Any], ruta: str) -> list[str]:
    """Errores de `valor` contra `esquema`, cada uno con la ruta del dato."""
    if desconocidas := palabras_desconocidas(esquema):
        raise ValueError(f"el esquema usa palabras que el validador no aplica: {', '.join(desconocidas)}")
    return errores_de(valor, esquema, ruta)


def errores_de(valor: object, esquema: dict[str, Any], ruta: str) -> list[str]:
    if "type" in esquema and not es_del_tipo(valor, esquema["type"]):
        return [f"{ruta}: debe ser {TIPOS[esquema['type']][1]}"]
    if "const" in esquema and valor != esquema["const"]:
        return [f"{ruta}: debe valer {esquema['const']}"]
    if "enum" in esquema and valor not in esquema["enum"]:
        opciones = esquema["enum"]
        return [f"{ruta}: «{valor}» no es {', '.join(opciones[:-1])} ni {opciones[-1]}" if len(opciones) > 1
                else f"{ruta}: debe valer {opciones[0]}"]
    if "pattern" in esquema and isinstance(valor, str) and not re.search(esquema["pattern"], valor):
        return [f"{ruta}: «{valor}» no cumple {esquema['pattern']}"]
    if isinstance(valor, dict):
        return validar_objeto(valor, esquema, ruta)
    if isinstance(valor, list):
        return validar_lista(valor, esquema, ruta)
    return []


def validar_objeto(valor: dict[str, Any], esquema: dict[str, Any], ruta: str) -> list[str]:
    propiedades, adicionales = esquema.get("properties", {}), esquema.get("additionalProperties", True)
    errores = [f"{ruta}: falta «{clave}»" for clave in esquema.get("required", []) if clave not in valor]
    if "propertyNames" in esquema:
        errores += [error for clave in valor for error in errores_de(clave, esquema["propertyNames"], ruta)]
    for clave, dato in valor.items():
        if clave in propiedades:
            errores += errores_de(dato, propiedades[clave], f"{ruta}.{clave}")
        elif adicionales is False:
            errores.append(f"{ruta}: clave desconocida «{clave}»")
        elif isinstance(adicionales, dict):
            errores += errores_de(dato, adicionales, f"{ruta}.{clave}")
    return errores


def validar_lista(valor: list[Any], esquema: dict[str, Any], ruta: str) -> list[str]:
    errores = []
    if len(valor) < esquema.get("minItems", 0):
        minimo = esquema["minItems"]
        errores.append(f"{ruta}: necesita al menos {minimo} {'elemento' if minimo == 1 else 'elementos'}")
    if "items" in esquema:
        for posicion, dato in enumerate(valor):
            errores += errores_de(dato, esquema["items"], f"{ruta}[{posicion}]")
    if esquema.get("uniqueItems"):
        vistos: list[Any] = []
        for dato in valor:
            if dato in vistos:
                errores.append(f"{ruta}: repite «{dato}»")
            vistos.append(dato)
    return errores
