import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_library_cases

from abitech_devkit import config


def escribir(ruta: Path, texto: str = "x") -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


class CajaTest(unittest.TestCase):
    def setUp(self) -> None:
        self.biblioteca = Path(tempfile.mkdtemp()) / "library"
        escribir(self.biblioteca / "tech/frontend/react.md", "react")
        escribir(self.biblioteca / "tech/frontend/skeleton.md", "skeleton")
        escribir(self.biblioteca / "tech/frontend/tanstack-query.md", "query")
        config.escribir_json(self.biblioteca / "catalog.json",
                           {"tech/react": {"requiere": ["tech/skeleton", "tech/tanstack-query"]}})
        parche = mock.patch.object(check_library_cases, "CONTEXTO", config.Contexto(self.biblioteca.parent))
        parche.start()
        self.addCleanup(parche.stop)
        self.caso = {"regla": "tech/react", "nombre": "x", "archivos": {"src/App.tsx": "export {}"}}

    def test_la_caja_lleva_la_regla_lo_que_requiere_y_los_archivos(self) -> None:
        caja = Path(tempfile.mkdtemp())

        check_library_cases.armar_caja(caja, self.caso, con_la_regla=True)

        self.assertEqual("react", (caja / ".claude/rules/tech/react.md").read_text(encoding="utf-8"))
        self.assertTrue((caja / ".claude/rules/tech/skeleton.md").exists())
        self.assertTrue((caja / ".claude/rules/tech/tanstack-query.md").exists())
        self.assertEqual("export {}", (caja / "src/App.tsx").read_text(encoding="utf-8"))

    def test_sin_la_regla_quedan_solo_las_que_requiere(self) -> None:
        caja = Path(tempfile.mkdtemp())

        check_library_cases.armar_caja(caja, self.caso, con_la_regla=False)

        self.assertFalse((caja / ".claude/rules/tech/react.md").exists())
        self.assertTrue((caja / ".claude/rules/tech/skeleton.md").exists())

    def test_una_practica_va_a_su_carpeta(self) -> None:
        escribir(self.biblioteca / "practices/release/tag.md", "tag")
        caja = Path(tempfile.mkdtemp())

        check_library_cases.armar_caja(caja, {"regla": "practices/release/tag", "archivos": {}}, con_la_regla=True)

        self.assertTrue((caja / ".claude/rules/practices/release/tag.md").exists())


class CajasTest(unittest.TestCase):
    def test_una_carpeta_bajo_el_usuario_heredaria_su_configuracion(self) -> None:
        self.assertTrue(check_library_cases.dentro_del_usuario(Path.home() / "tmp"))

    def test_una_carpeta_fuera_del_usuario_vale(self) -> None:
        self.assertFalse(check_library_cases.dentro_del_usuario(Path(Path.home().anchor) / "cajas"))


class UnoPorReglaTest(unittest.TestCase):
    def test_queda_el_primer_caso_de_cada_regla(self) -> None:
        lista = [{"regla": "tech/a", "nombre": "1"}, {"regla": "tech/a", "nombre": "2"}, {"regla": "tech/b", "nombre": "3"}]

        self.assertEqual(["1", "3"], [c["nombre"] for c in check_library_cases.uno_por_regla(lista)])


class GastoTest(unittest.TestCase):
    def test_pasar_el_tope_detiene_la_corrida(self) -> None:
        gasto = check_library_cases.Gasto(tope_usd=1.0)
        gasto.sumar(0.6)

        with self.assertRaises(check_library_cases.TopeDeGasto):
            gasto.sumar(0.6)

    def test_sin_tope_solo_suma(self) -> None:
        gasto = check_library_cases.Gasto(tope_usd=None)
        gasto.sumar(5.0)

        self.assertEqual(5.0, gasto.total_usd)


class VeredictoTest(unittest.TestCase):
    def test_pasa_si_cumple_con_la_regla_y_falla_sin_ella(self) -> None:
        self.assertEqual("PASA", check_library_cases.veredicto(con=3, sin=0, muestras=3))

    def test_un_caso_que_pasa_sin_la_regla_no_prueba_nada(self) -> None:
        self.assertEqual("NO DISCRIMINA", check_library_cases.veredicto(con=3, sin=2, muestras=3))

    def test_falla_si_no_cumple_con_la_regla(self) -> None:
        self.assertEqual("FALLA", check_library_cases.veredicto(con=1, sin=0, muestras=3))


if __name__ == "__main__":
    unittest.main()
