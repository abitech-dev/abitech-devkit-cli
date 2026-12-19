import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import medir_motor


class ContarTest(unittest.TestCase):
    def test_suma_las_copias_de_reglas_sin_las_skills(self) -> None:
        piezas = {"a": ["tech/python.md", "skills/x"], "b": ["tech/python.md", "practices/release/tag.md"]}
        configuracion = {"proyectos": {"a": {}, "b": {}}}

        with mock.patch.object(medir_motor.biblioteca, "piezas_de", lambda _, etiqueta: piezas[etiqueta]):
            cuenta = medir_motor.contar(configuracion)

        self.assertEqual({"organizaciones": 1, "proyectos": 2, "reglas": 2, "copias": 3, "mas_repetida": 2}, cuenta)


if __name__ == "__main__":
    unittest.main()
