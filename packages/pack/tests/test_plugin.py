"""El pack como plugin de Claude Code y el marketplace del repositorio."""

import json
import tomllib
import unittest
from pathlib import Path

PACK = Path(__file__).resolve().parent.parent
RAIZ = PACK / "src/abitech_devkit_pack"
REPOSITORIO = PACK.parent.parent
# En ~/.claude los hooks viven en hooks/; en el plugin, en su carpeta del pack.
MARCA_HOME, EN_EL_PLUGIN = "{CLAUDE_HOME}/hooks/", "${CLAUDE_PLUGIN_ROOT}/global/hooks/"


def leer(ruta: Path) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8"))


def manifiesto() -> dict:
    return leer(RAIZ / ".claude-plugin/plugin.json")


def rutas_del_manifiesto() -> list[str]:
    datos = manifiesto()
    return [*datos["skills"], *datos["agents"], datos["hooks"]]


class ManifiestoTest(unittest.TestCase):
    def test_lleva_la_version_de_la_distribucion(self) -> None:
        with (PACK / "pyproject.toml").open("rb") as archivo:
            version = tomllib.load(archivo)["project"]["version"]

        self.assertEqual(version, manifiesto()["version"])

    def test_cada_ruta_existe_dentro_del_pack(self) -> None:
        for ruta in rutas_del_manifiesto():
            self.assertTrue(ruta.startswith("./"), ruta)
            self.assertTrue((RAIZ / ruta).resolve().is_relative_to(RAIZ), ruta)
            self.assertTrue((RAIZ / ruta).exists(), ruta)

    def test_lleva_todas_las_skills_del_pack(self) -> None:
        carpetas = {RAIZ / ruta for ruta in manifiesto()["skills"]}
        skills = {s.parent.name for c in carpetas for s in c.glob("*/SKILL.md")}

        self.assertEqual({s.parent.name for s in RAIZ.glob("*/skills/*/SKILL.md")}, skills)

    def test_los_hooks_son_los_de_los_ajustes_de_claude(self) -> None:
        ajustes = json.dumps(leer(RAIZ / "agents/claude/settings.json")["hooks"])

        self.assertEqual(json.loads(ajustes.replace(MARCA_HOME, EN_EL_PLUGIN)),
                         leer(RAIZ / manifiesto()["hooks"])["hooks"])


class MarketplaceTest(unittest.TestCase):
    def test_ofrece_el_pack_por_su_nombre_y_carpeta(self) -> None:
        mercado = leer(REPOSITORIO / ".claude-plugin/marketplace.json")
        entrada = next(p for p in mercado["plugins"] if p["name"] == manifiesto()["name"])

        self.assertEqual(RAIZ, (REPOSITORIO / entrada["source"]).resolve())


if __name__ == "__main__":
    unittest.main()
