"""El README repite el mensaje y la instalación de la portada del sitio."""

import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FRAGMENTOS = RAIZ / "fragmentos"


class ReadmeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.texto = (RAIZ / "README.md").read_text(encoding="utf-8")

    def test_lleva_el_mensaje_para_claude_code_del_sitio(self) -> None:
        mensaje = (FRAGMENTOS / "prompt-claude-code.txt").read_text(encoding="utf-8").strip()

        self.assertIn(mensaje, self.texto)

    def test_lleva_el_comando_de_instalacion_del_sitio(self) -> None:
        comando = (FRAGMENTOS / "instalar.txt").read_text(encoding="utf-8").strip()

        self.assertIn(comando, self.texto)


if __name__ == "__main__":
    unittest.main()
