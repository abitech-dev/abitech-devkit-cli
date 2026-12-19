"""Frases que el motor imprime."""

VOCALES = "aeiouáéíóú"


def contar(numero: int, frase: str) -> str:
    """El número con la frase concordada; en plural, cada palabra suma s o es."""
    if numero != 1:
        frase = " ".join(palabra + ("s" if palabra[-1] in VOCALES else "es") for palabra in frase.split())
    return f"{numero} {frase}"
