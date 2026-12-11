"""Muestra, columna por columna, la fila de una matriz de QA que lleva un ID.

Uso: python leer_observacion.py <matriz.xlsx> <ID>
"""
import sys

import openpyxl


def fila_con_id(libro, identificador):
    """Devuelve la hoja, la fila de cabecera y la fila del ID."""
    for hoja in libro.worksheets:
        for fila in hoja.iter_rows():
            if any(str(c.value).strip() == identificador for c in fila if c.value is not None):
                candidatas = range(1, fila[0].row)
                cabecera = next((r for r in candidatas
                                 if any(c.value == "Estado de levantamiento" for c in hoja[r])), None)
                cabecera = cabecera or next(r for r in candidatas
                                            if sum(c.value is not None for c in hoja[r]) >= 5)
                return hoja, cabecera, fila[0].row
    sys.exit(f"No se encontró {identificador} en ninguna hoja.")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")
    libro = openpyxl.load_workbook(sys.argv[1], data_only=True)
    hoja, cabecera, numero = fila_con_id(libro, sys.argv[2])
    print(f"Hoja «{hoja.title}», fila {numero}")
    for celda in hoja[numero]:
        if celda.value is None:
            continue
        titulo = hoja.cell(cabecera, celda.column).value or celda.column_letter
        enlace = f"  ({celda.hyperlink.target})" if celda.hyperlink else ""
        print(f"- {' '.join(str(titulo).split())}: {celda.value}{enlace}")


if __name__ == "__main__":
    main()
