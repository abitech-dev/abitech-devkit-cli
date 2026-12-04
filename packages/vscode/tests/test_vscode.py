import contextlib
import io
import json
import unittest
from unittest import mock

from abitech_devkit_vscode import instalar

CONFIGURACION = {
    "base": {
        "extensiones": ["anthropic.claude-code", "editorconfig.editorconfig"],
        "ajustes": {"editor.fontSize": 13, "editor.formatOnSave": True},
        "atajos": [],
    },
    "perfiles": {
        "Python": {
            "stacks": ["django-api"],
            "extensiones": ["ms-python.python", "editorconfig.editorconfig"],
            "ajustes": {"editor.fontSize": 14},
        }
    },
}


class PerfilesTest(unittest.TestCase):
    def test_suma_la_base_sin_repetir(self) -> None:
        self.assertEqual(
            instalar.extensiones_del_perfil(CONFIGURACION, "Python"),
            ["anthropic.claude-code", "editorconfig.editorconfig", "ms-python.python"],
        )

    def test_el_perfil_por_defecto_lleva_solo_la_base(self) -> None:
        self.assertEqual(
            instalar.extensiones_del_perfil(CONFIGURACION, None),
            ["anthropic.claude-code", "editorconfig.editorconfig"],
        )

    def test_el_ajuste_del_perfil_gana_al_de_la_base(self) -> None:
        ajustes = instalar.ajustes_del_perfil(CONFIGURACION, "Python")
        self.assertEqual(ajustes["editor.fontSize"], 14)
        self.assertTrue(ajustes["editor.formatOnSave"])

    def test_wsl_recibe_las_mismas_extensiones(self) -> None:
        ajustes = instalar.ajustes_del_perfil(CONFIGURACION, "Python")
        self.assertEqual(
            ajustes["remote.defaultExtensionsIfInstalledLocally"],
            instalar.extensiones_del_perfil(CONFIGURACION, "Python"),
        )


class CatalogoTest(unittest.TestCase):
    """Cada stack del catálogo abre un solo perfil."""

    def test_ningun_stack_esta_en_dos_perfiles(self) -> None:
        configuracion = json.loads(instalar.CATALOGO.read_text(encoding="utf-8"))
        asignados = [s for p in configuracion["perfiles"].values() for s in p["stacks"]]
        self.assertEqual(len(asignados), len(set(asignados)))


class AyudaTest(unittest.TestCase):
    def test_ayuda_no_instala_nada(self) -> None:
        with mock.patch.object(instalar, "instalar_perfil") as instalar_perfil, \
                contextlib.redirect_stdout(io.StringIO()) as salida:
            with self.assertRaises(SystemExit) as fin:
                instalar.main(["--help"])

        self.assertEqual(0, fin.exception.code)
        instalar_perfil.assert_not_called()
        self.assertIn("perfiles.json", salida.getvalue())

    def test_argumento_desconocido_no_instala_nada(self) -> None:
        with mock.patch.object(instalar, "instalar_perfil") as instalar_perfil, \
                contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as fin:
                instalar.main(["--perfil-inventado"])

        self.assertEqual(2, fin.exception.code)
        instalar_perfil.assert_not_called()


if __name__ == "__main__":
    unittest.main()
