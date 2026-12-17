"""La biblioteca y los perfiles del pack, revisados con el motor."""

import json
import tempfile
import unittest
from importlib import resources
from pathlib import Path
from typing import Any

from abitech_devkit import biblioteca, config, deteccion

RAIZ = Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack"


class CatalogoTest(unittest.TestCase):
    def test_el_catalogo_y_los_perfiles_no_tienen_errores(self) -> None:
        configuracion = {"global": {"destino": "~", "rutas": []}, "projects": {}, "contexto": config.Contexto(RAIZ)}

        self.assertEqual([], biblioteca.revisar(configuracion))

    def test_dos_estrategias_de_ramas_chocan(self) -> None:
        catalogo = config.leer_json(RAIZ / "library/catalog.json")

        self.assertIn("practices/branching/git-flow", catalogo["practices/branching/trunk-based"]["choca_con"])


PYPROJECT = '[project]\nname = "x"\ndependencies = [{}]\n'
PUBLICA = "steps:\n  - uses: pypa/gh-action-pypi-publish@v1\n"
TIPICOS = {
    "laravel-inertia-vue": {"composer.json": {"require": {"laravel/framework": "^12", "inertiajs/inertia-laravel": "^2"}},
                            "package.json": {"dependencies": {"vue": "^3"}}},
    "laravel-package": {"composer.json": {"require": {"illuminate/support": "^12"},
                                          "require-dev": {"orchestra/testbench": "^10"}}},
    "django-api": {"pyproject.toml": PYPROJECT.format('"django>=5", "djangorestframework>=3"')},
    "django-package": {"pyproject.toml": PYPROJECT.format('"django>=5"') + '\n[build-system]\nrequires = ["hatchling"]\n',
                       ".github/workflows/release.yml": PUBLICA},
    "python-cli": {"pyproject.toml": PYPROJECT.format("")},
    "react-spa": {"package.json": {"dependencies": {"react": "^19"}, "devDependencies": {
        "typescript": "^5", "tailwindcss": "^4"}}},
    "angular-spa": {"package.json": {"dependencies": {"@angular/core": "^20"}, "devDependencies": {"typescript": "^5"}}},
    "astro-site": {"package.json": {"dependencies": {"astro": "^5", "tailwindcss": "^4"}}},
    "aspnet-api": {"Api/Api.csproj": '<Project Sdk="Microsoft.NET.Sdk.Web"></Project>'},
    "typescript-cli": {"package.json": {"files": ["dist"], "devDependencies": {"typescript": "^5"}}},
}
# Tienen las mismas reglas; detect elige el primero por nombre.
IGUALES = {"typescript-package": "typescript-cli"}


def proyecto(archivos: dict[str, Any]) -> Path:
    carpeta = Path(tempfile.mkdtemp())
    for nombre, contenido in archivos.items():
        destino = carpeta / nombre
        destino.parent.mkdir(parents=True, exist_ok=True)
        texto = contenido if isinstance(contenido, str) else json.dumps(contenido)
        destino.write_text(texto, encoding="utf-8")
    return carpeta


class DeteccionTest(unittest.TestCase):
    def test_cada_perfil_se_propone_en_un_proyecto_tipico_de_su_stack(self) -> None:
        contexto = config.Contexto(RAIZ)
        self.assertEqual(sorted(f.stem for f in (RAIZ / "profiles").glob("*.json")), sorted([*TIPICOS, *IGUALES]))
        for perfil, archivos in TIPICOS.items():
            with self.subTest(perfil=perfil):
                detectadas = deteccion.reglas_detectadas(contexto, proyecto(archivos))

                self.assertEqual(perfil, deteccion.propuesta(contexto, detectadas).perfil, detectadas)

    def test_python_package_pide_un_workflow_que_publique(self) -> None:
        contexto = config.Contexto(RAIZ)
        construible = {"pyproject.toml": PYPROJECT.format("") + '\n[build-system]\nrequires = ["uv_build"]\n'}
        casos = {
            "sin workflow": (construible, False),
            "con la acción de PyPI": ({**construible, ".github/workflows/release.yml": PUBLICA}, True),
            "con uv publish": ({**construible, ".github/workflows/release.yml": "run: uv publish\n"}, True),
        }
        for caso, (archivos, publica) in casos.items():
            with self.subTest(caso=caso):
                detectadas = deteccion.reglas_detectadas(contexto, proyecto(archivos))

                self.assertEqual(publica, "python-package" in detectadas, detectadas)


class PerfilesDeVSCodeTest(unittest.TestCase):
    def test_cada_stack_de_profiles_tiene_un_perfil(self) -> None:
        perfiles = json.loads(resources.files("abitech_devkit_vscode").joinpath("perfiles.json").read_text("utf-8"))
        asignados = [s for p in perfiles["perfiles"].values() for s in p["stacks"]]

        self.assertEqual(sorted(asignados), sorted(f.stem for f in (RAIZ / "profiles").glob("*.json")))


if __name__ == "__main__":
    unittest.main()
