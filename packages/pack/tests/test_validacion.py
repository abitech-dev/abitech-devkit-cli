import unittest

from abitech_devkit_pack import RAIZ, revisar_regla

from abitech_devkit.adaptadores import claude
from abitech_devkit.adaptadores import validador_claude as validador
from abitech_devkit.biblioteca import indice_de


class ValidacionDelPackTest(unittest.TestCase):
    """Toda la base y la biblioteca, también lo que ninguna organización elige."""

    def test_la_base_y_la_biblioteca_pasan_el_validador_del_motor(self) -> None:
        base = validador.de_la_carpeta(RAIZ / "global")
        biblioteca = {claude.en_claude(clave): archivo for clave, archivo in indice_de(RAIZ / "library").items()}

        informe = validador.validar_base(base, biblioteca, ajustes=RAIZ / "agents/claude/settings.json",
                                         marca=claude.MARCA_HOME, revisiones=[revisar_regla])

        self.assertTrue(any(clave.startswith("rules/tech/") for clave in biblioteca))
        self.assertEqual([], informe.errores)


if __name__ == "__main__":
    unittest.main()
