import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import medir_contexto
from medir_contexto import Muestra


class ResumirTest(unittest.TestCase):
    def test_compara_lo_cargado_con_todo_siempre(self) -> None:
        filas = [Muestra("a", 350, 1400, 70), Muestra("a", 700, 1400, 70), Muestra("b", 70, 700, 35)]

        resumen = medir_contexto.resumir(filas)

        self.assertEqual((2, 3), (resumen["proyectos"], resumen["muestras"]))
        self.assertAlmostEqual(1120 / 3500, resumen["cargado"])
        self.assertEqual((0.1, 0.5), (resumen["minimo"], resumen["maximo"]))
        self.assertAlmostEqual(70 / 2.25, resumen["tokens_piso"])
        self.assertAlmostEqual(350 / 2.25, resumen["tokens"])
        self.assertAlmostEqual(700 / 2.25, resumen["tokens_maximo"])
        self.assertAlmostEqual(1400 / 2.25, resumen["tokens_todo"])


if __name__ == "__main__":
    unittest.main()
