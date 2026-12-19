import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack"
# La base viaja a los proyectos compartidos, donde no hay repositorio central.
DE_LA_MAQUINA = re.compile(r"[A-Za-z]:/\w|~/\.claude/skills/|\bsync\.py\b|devkit\.(json|toml)|abitech-devkit-config")
# Un patrón de `paths` no es una referencia.
PERMITIDAS = {("rules/core/06-ai-instructions.md", '  - "devkit.toml"')}


class BaseAutocontenidaTest(unittest.TestCase):
    def test_ninguna_regla_ni_skill_de_la_base_nombra_el_repositorio_central(self) -> None:
        halladas = []
        for archivo in sorted((RAIZ / "global").rglob("*.md")):
            relativa = archivo.relative_to(RAIZ / "global").as_posix()
            for numero, linea in enumerate(archivo.read_text(encoding="utf-8").splitlines(), 1):
                if DE_LA_MAQUINA.search(linea) and not any(
                        relativa == ruta and marca in linea for ruta, marca in PERMITIDAS):
                    halladas.append(f"{relativa}:{numero}: {linea.strip()[:80]}")

        self.assertEqual([], halladas)


class AjustesTest(unittest.TestCase):
    def test_los_ajustes_no_habilitan_plugins_de_terceros(self) -> None:
        ajustes = json.loads((RAIZ / "agents/claude/settings.json").read_text(encoding="utf-8"))

        self.assertEqual([], [c for c in ("enabledPlugins", "extraKnownMarketplaces") if c in ajustes])


# El pack sirve a cualquier organización; la marca de quien lo mantiene
# vive en su repositorio de configuración.
MARCA = re.compile(r"abitech", re.IGNORECASE)
# El módulo Python, el nombre del pack y el repositorio de devkit no son la marca.
NOMBRES_DEL_PRODUCTO = re.compile(r"abitech_devkit_pack|pack `abitech`|https://(raw\.githubusercontent|github)\.com/abitech-dev/abitech-devkit-cli/\S*")


class NeutralidadTest(unittest.TestCase):
    def test_la_base_y_la_biblioteca_no_nombran_a_quien_mantiene_el_pack(self) -> None:
        halladas = []
        for carpeta in ("global", "library"):
            for archivo in sorted(p for p in (RAIZ / carpeta).rglob("*") if p.is_file() and "__pycache__" not in p.parts):
                relativa = archivo.relative_to(RAIZ).as_posix()
                for numero, linea in enumerate(archivo.read_text(encoding="utf-8").splitlines(), 1):
                    if MARCA.search(NOMBRES_DEL_PRODUCTO.sub("", linea)):
                        halladas.append(f"{relativa}:{numero}: {linea.strip()[:80]}")

        self.assertEqual([], halladas)
