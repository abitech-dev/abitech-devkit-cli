"""Registra el levantamiento de una fila en la copia de la matriz de QA.

Uso: python registrar_levantamiento.py <copia.xlsx> <ID>
         --estado <ESTADO> [--comentario <texto>] [--duplicado <ID>]

Escribe en las columnas «Estado de levantamiento» y «Comentarios DEV» de
la hoja que contiene el ID. El archivo debe estar cerrado en Excel.
"""
import argparse
import sys

import openpyxl
from openpyxl.styles import Alignment

ESTADOS = {"PENDIENTE", "EN CURSO", "PENDIENTE DE PUBLICAR", "PUBLICADO",
           "NO ES ERROR", "DUPLICADO"}


def columna(hoja, cabecera, nombre):
    for celda in hoja[cabecera]:
        if celda.value and " ".join(str(celda.value).split()) == nombre:
            return celda.column
    sys.exit(f"La hoja «{hoja.title}» no tiene la columna «{nombre}».")


def main():
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("matriz")
    argumentos.add_argument("id")
    argumentos.add_argument("--estado", required=True, choices=sorted(ESTADOS))
    argumentos.add_argument("--comentario")
    argumentos.add_argument("--duplicado", help="ID de la fila que tiene la misma causa")
    datos = argumentos.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    libro = openpyxl.load_workbook(datos.matriz)
    for hoja in libro.worksheets:
        for fila in hoja.iter_rows():
            if not any(str(c.value).strip() == datos.id for c in fila if c.value is not None):
                continue
            numero = fila[0].row
            cabecera = next(r for r in range(numero - 1, 0, -1)
                            if any(c.value == "Estado de levantamiento" for c in hoja[r]))
            hoja.cell(numero, columna(hoja, cabecera, "Estado de levantamiento"), datos.estado)
            if datos.comentario:
                celda = hoja.cell(numero, columna(hoja, cabecera, "Comentarios DEV"), datos.comentario)
                celda.alignment = Alignment(wrap_text=True, vertical="top")
            if datos.duplicado:
                hoja.cell(numero, columna(hoja, cabecera, "Duplicado de"), datos.duplicado)
            try:
                libro.save(datos.matriz)
            except PermissionError:
                sys.exit("No se pudo guardar: cierre el archivo en Excel y repita.")
            print(f"{datos.id} en «{hoja.title}»: {datos.estado}")
            return
    sys.exit(f"No se encontró {datos.id} en ninguna hoja.")


if __name__ == "__main__":
    main()
