"""Lo que `core/08` pide a una regla y el motor no revisa por sí solo.

`devkit check` llama a `revisar_regla` con cada regla que valida.
"""

import re

MAX_CARACTERES = 80
HISTORIAL = re.compile(r"SCRUM[- ]?\d+|\b20\d\d-\d\d-\d\d\b")


def cuerpo_de(texto: str) -> str:
    if not texto.startswith("---"):
        return texto
    fin = texto.find("\n---", 3)
    return texto if fin == -1 else texto[fin + 4:]


def revisar_regla(relativa: str, texto: str) -> list[str]:
    """Historial, títulos gritados y, en una regla propia, el ancho de la prosa."""
    cuerpo = cuerpo_de(texto)
    avisos = [f"«{marca}» es historial; la regla dice lo vigente" for marca in HISTORIAL.findall(cuerpo)]
    # Una sigla tiene hasta tres letras casi siempre; dos palabras largas en
    # mayúsculas son un título gritado.
    avisos += [f"título en mayúsculas «{titulo[:40]}»" for titulo in re.findall(r"\*\*([^*`]+)\*\*", cuerpo)
               if len(re.findall(r"\b[A-ZÁÉÍÓÚÑ]{4,}\b", titulo)) >= 2]
    if relativa.startswith("rules/project/"):
        largas, en_codigo = 0, False
        for linea in cuerpo.splitlines():
            if linea.lstrip().startswith("```"):
                en_codigo = not en_codigo
            elif not en_codigo and not linea.lstrip().startswith("|") and len(linea) > MAX_CARACTERES:
                largas += 1
        if largas:
            avisos.append(f"{largas} líneas de prosa pasan de {MAX_CARACTERES} caracteres")
    return avisos
