"""La biblioteca y los perfiles del pack, revisados con el motor."""

import json
import re
import tempfile
import unittest
from pathlib import Path
from typing import Any

from abitech_devkit import biblioteca, config, deteccion

PACK = Path(__file__).resolve().parent.parent
RAIZ = PACK / "src/abitech_devkit_pack"
SITIO = PACK.parent.parent / "docs/referencia/contenido-del-pack.md"
# Cada fila de la tabla «Contenido» del README y los archivos que cuenta.
PIEZAS = {
    "global/rules/core": "global/rules/core/*.md",
    "global/rules/tech": "global/rules/tech/*.md",
    "global/hooks": "global/hooks/*.py",
    "global/skills": "global/skills/*/SKILL.md",
    "library/tech": "library/tech/*/*.md",
    "library/practices": "library/practices/*/*.md",
    "library/skills": "library/skills/*/SKILL.md",
    "library/mcp": "library/mcp/*.json",
    "profiles": "profiles/*.json",
}


class CatalogoTest(unittest.TestCase):
    def test_el_catalogo_y_los_perfiles_no_tienen_errores(self) -> None:
        configuracion = config.de_una_organizacion(RAIZ, {"global": {"destino": "~", "rutas": []}})

        self.assertEqual([], biblioteca.revisar(configuracion))

    def test_una_regla_solo_cita_las_que_viajan_con_ella(self) -> None:
        catalogo = config.leer_json(RAIZ / "library/catalog.json")
        base = {f"tech/{r.stem}" for r in (RAIZ / "global/rules/tech").glob("*.md")}

        def requeridas(identificador: str) -> set[str]:
            pendientes, vistas = [identificador], set()
            while pendientes:
                for requisito in catalogo.get(pendientes.pop(), {}).get("requiere", []):
                    if requisito not in vistas:
                        vistas.add(requisito)
                        pendientes.append(requisito)
            return vistas

        rotas = []
        for regla in sorted((RAIZ / "library/tech").glob("*/*.md")):
            identificador = f"tech/{regla.stem}"
            viajan = {identificador} | base | requeridas(identificador)
            citadas = re.findall(r"`(tech/[a-z0-9-]+)\.md`", regla.read_text(encoding="utf-8"))
            rotas += [f"{identificador} cita {c}" for c in citadas if c not in viajan]

        self.assertEqual([], rotas)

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



class ReadmeTest(unittest.TestCase):
    def test_la_tabla_de_contenido_cuenta_lo_que_trae_el_pack(self) -> None:
        for readme in ("README.md", "README.en.md"):
            texto = (PACK / readme).read_text(encoding="utf-8")
            for carpeta, patron in PIEZAS.items():
                with self.subTest(readme=readme, carpeta=carpeta):
                    fila = re.search(rf"^\| `{carpeta}` \| (\d+) ", texto, re.MULTILINE)

                    self.assertIsNotNone(fila)
                    self.assertEqual(len(list(RAIZ.glob(patron))), int(fila.group(1)) if fila else None)


class PaginaDelSitioTest(unittest.TestCase):
    def setUp(self) -> None:
        self.texto = SITIO.read_text(encoding="utf-8")

    def test_la_tabla_de_carpetas_cuenta_lo_que_trae_el_pack(self) -> None:
        for carpeta, patron in PIEZAS.items():
            with self.subTest(carpeta=carpeta):
                fila = re.search(rf"^\| `{carpeta}` \| (\d+) ", self.texto, re.MULTILINE)

                self.assertIsNotNone(fila)
                self.assertEqual(len(list(RAIZ.glob(patron))), int(fila.group(1)) if fila else None)

    def test_nombra_cada_regla_skill_y_perfil_del_pack(self) -> None:
        patrones = ("global/rules/*/*.md", "library/tech/*/*.md", "library/practices/*/*.md",
                    "global/hooks/*.py", "profiles/*.json", "library/mcp/*.json")
        piezas = [p for patron in patrones for p in RAIZ.glob(patron)]
        nombres = [p.stem if p.suffix != ".py" else p.name for p in piezas]
        nombres += [p.name for p in [*RAIZ.glob("global/skills/*"), *RAIZ.glob("library/skills/*")] if p.is_dir()]
        faltan = [n for n in nombres if f"`{n}`" not in self.texto and f"/{n}`" not in self.texto]

        self.assertEqual([], faltan)


if __name__ == "__main__":
    unittest.main()
