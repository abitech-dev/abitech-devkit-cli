"""La biblioteca y los perfiles del pack, revisados con el motor."""

import json
import unittest
from importlib import resources
from pathlib import Path

from abitech_devkit import biblioteca, config

RAIZ = Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack"


def setUpModule() -> None:
    config.fijar_raiz(RAIZ)


class CatalogoTest(unittest.TestCase):
    def test_el_catalogo_y_los_perfiles_no_tienen_errores(self) -> None:
        configuracion = {"global": {"destino": "~", "rutas": []}, "projects": {}}

        self.assertEqual([], biblioteca.revisar(configuracion))

    def test_dos_estrategias_de_ramas_chocan(self) -> None:
        catalogo = config.leer_json(RAIZ / "library/catalog.json")

        self.assertIn("practices/branching/git-flow", catalogo["practices/branching/trunk-based"]["choca_con"])


class PerfilesDeVSCodeTest(unittest.TestCase):
    def test_cada_stack_de_profiles_tiene_un_perfil(self) -> None:
        perfiles = json.loads(resources.files("abitech_devkit_vscode").joinpath("perfiles.json").read_text("utf-8"))
        asignados = [s for p in perfiles["perfiles"].values() for s in p["stacks"]]

        self.assertEqual(sorted(asignados), sorted(f.stem for f in (RAIZ / "profiles").glob("*.json")))


if __name__ == "__main__":
    unittest.main()
