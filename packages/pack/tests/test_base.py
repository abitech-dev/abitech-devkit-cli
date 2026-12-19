import json
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack"
# La base viaja a los proyectos compartidos, donde no hay repositorio central.
DE_LA_MAQUINA = re.compile(r"[A-Za-z]:/\w|~/\.claude/skills/|\bsync\.py\b|devkit\.(json|toml)|abitech-devkit-config")
# Un patrón de `paths` y un ejemplo de nombre de repositorio no son referencias.
PERMITIDAS = {("rules/core/06-ai-instructions.md", '  - "devkit.toml"'),
              ("skills/naming-repositories/SKILL.md", "abitech-devkit-config")}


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
