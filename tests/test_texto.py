import unittest

from abitech_devkit.texto import contar


class ContarTest(unittest.TestCase):
    def test_con_uno_deja_la_frase_en_singular(self) -> None:
        self.assertEqual("1 archivo guardado", contar(1, "archivo guardado"))

    def test_con_otra_cantidad_pone_cada_palabra_en_plural(self) -> None:
        self.assertEqual("0 archivos aplicados", contar(0, "archivo aplicado"))
        self.assertEqual("3 diferencias", contar(3, "diferencia"))

    def test_una_palabra_terminada_en_consonante_suma_es(self) -> None:
        self.assertEqual("2 errores", contar(2, "error"))


if __name__ == "__main__":
    unittest.main()
