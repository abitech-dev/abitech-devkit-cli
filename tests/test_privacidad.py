"""Lo publicado no lleva rutas de una máquina ni nombres de una organización."""

import os
import re
import subprocess
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# Rutas de una persona o de una máquina concreta; los ejemplos usan `persona`.
RUTAS_DE_MAQUINA = re.compile(r"C:[/\\]Users[/\\](?!persona)|/home/(?!persona\b)\w+|/Users/(?!persona\b)\w+")
# Una lista privada de nombres prohibidos, uno por línea, fuera del repositorio.
VARIABLE_DE_NOMBRES = "DEVKIT_NOMBRES_PRIVADOS"


def publicados() -> list[Path]:
    salida = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                            cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", check=False)
    nombres = salida.stdout.splitlines() if salida.returncode == 0 else []
    return [RAIZ / n for n in nombres if (RAIZ / n).is_file() and n != "LICENSE" and not n.endswith("/LICENSE")]


def texto(archivo: Path) -> str:
    return archivo.read_bytes().decode("utf-8", errors="ignore")


class PrivacidadTest(unittest.TestCase):
    def test_sin_rutas_de_una_maquina(self) -> None:
        hallazgos = [f"{a.relative_to(RAIZ)}: {m.group()}" for a in publicados()
                     for m in RUTAS_DE_MAQUINA.finditer(texto(a))]

        self.assertEqual([], hallazgos)

    @unittest.skipUnless(os.environ.get(VARIABLE_DE_NOMBRES), f"sin {VARIABLE_DE_NOMBRES}")
    def test_sin_nombres_de_clientes(self) -> None:
        lista = Path(os.environ[VARIABLE_DE_NOMBRES]).read_text(encoding="utf-8").splitlines()
        nombres = [n.strip().lower() for n in lista if n.strip() and not n.startswith("#")]
        hallazgos = [f"{a.relative_to(RAIZ)}: {n}" for a in publicados() for n in nombres if n in texto(a).lower()]

        self.assertEqual([], hallazgos)


if __name__ == "__main__":
    unittest.main()
