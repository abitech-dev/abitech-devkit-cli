import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from abitech_devkit import config
from abitech_devkit.adaptadores import agents_md


def escribir(ruta: Path, texto: str = "x") -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


class Repositorio(unittest.TestCase):
    """Un repositorio central, un proyecto con git y un home en carpetas temporales."""

    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        self.home = self.raiz / "home"
        self.proyecto = self.raiz / "proyecto"
        biblioteca = self.raiz / "library"
        escribir(biblioteca / "tech/backend/laravel.md", '---\npaths:\n  - "**/*.php"\n---\n\n# Laravel\n')
        escribir(biblioteca / "skills/creating-laravel-endpoints/SKILL.md", "---\nname: x\n---\n")
        escribir(self.raiz / "global/rules/core/00-conducta.md", "# Conducta\n\nSin relleno.\n")
        escribir(self.raiz / "global/rules/core/06-config.md", '---\npaths:\n  - "**/AGENTS.md"\n---\n\n# Config\n')
        escribir(self.raiz / "global/skills/testing-changes/SKILL.md", "---\nname: testing-changes\n---\n")
        escribir(self.raiz / "projects/demo/CLAUDE.md", "# Demo\n\nComandos del proyecto.\n")
        escribir(self.raiz / "projects/demo/.claude/rules/project/domain/citas.md",
                 '---\npaths:\n  - "app/Citas/**"\n---\n\n# Citas\n')
        self.proyecto.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.proyecto, check=True)
        for parche in (mock.patch.object(agents_md, "home_codex", lambda: self.home / ".codex"),
                       mock.patch.object(agents_md, "home_agentes", lambda: self.home / ".agents")):
            parche.start()
        self.addCleanup(mock.patch.stopall)
        self.home.mkdir()

    def configuracion(self, **proyecto) -> dict:
        return {"global": {"destino": str(self.home / ".claude"), "rutas": ["rules/core", "skills/testing-changes"]},
                "proyectos": {"demo": {"destino": str(self.proyecto), "modo": "privado",
                                      "mas": ["laravel", "creating-laravel-endpoints"], **proyecto}},
                "contexto": config.Contexto(self.raiz)}


class AgentsDelProyectoTest(Repositorio):
    def test_lleva_el_claude_md_y_un_indice_de_reglas_por_ruta(self) -> None:
        texto = agents_md.agents_md_proyecto(self.configuracion(), "demo")

        self.assertTrue(texto.startswith(agents_md.MARCA))
        self.assertIn("Comandos del proyecto.", texto)
        self.assertIn("`**/*.php` → `.agents/rules/tech/laravel.md`", texto)
        self.assertIn("`app/Citas/**` → `.agents/rules/project/domain/citas.md`", texto)

    def test_el_aviso_del_indice_no_nombra_a_un_agente(self) -> None:
        texto = agents_md.agents_md_proyecto(self.configuracion(), "demo")

        self.assertNotIn("Codex", texto)

    def test_aplicar_escribe_reglas_skills_y_las_saca_de_git(self) -> None:
        agents_md.ejecutar("apply", "demo", self.configuracion())

        self.assertIn("Comandos del proyecto.", (self.proyecto / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertIn("# Laravel", (self.proyecto / ".agents/rules/tech/laravel.md").read_text(encoding="utf-8"))
        self.assertTrue((self.proyecto / ".agents/skills/creating-laravel-endpoints/SKILL.md").exists())
        exclusion = (self.proyecto / ".git/info/exclude").read_text(encoding="utf-8")
        self.assertIn("/AGENTS.md", exclusion)
        self.assertIn("/.agents/", exclusion)
        self.assertFalse(agents_md.ejecutar("status", "demo", self.configuracion()))

    def test_validar_acepta_un_agents_md_que_cabe(self) -> None:
        self.assertFalse(agents_md.validar(self.configuracion(), "demo"))

    def test_validar_rechaza_un_agents_md_que_codex_no_lee_entero(self) -> None:
        escribir(self.raiz / "projects/demo/CLAUDE.md", "# Demo\n\n" + "x" * agents_md.TOPE_DE_CODEX)
        salida = io.StringIO()

        with redirect_stdout(salida):
            fallo = agents_md.validar(self.configuracion(), "demo")

        self.assertTrue(fallo)
        self.assertIn("AGENTS.md pesa", salida.getvalue())

    def test_estado_avisa_si_el_agents_md_se_edito_a_mano(self) -> None:
        agents_md.ejecutar("apply", "demo", self.configuracion())
        escribir(self.proyecto / "AGENTS.md", agents_md.MARCA + "\neditado")

        self.assertTrue(agents_md.ejecutar("status", "demo", self.configuracion()))

    def test_no_pisa_un_agents_md_propio_del_proyecto(self) -> None:
        escribir(self.proyecto / "AGENTS.md", "# Del equipo\n")

        agents_md.ejecutar("apply", "demo", self.configuracion())

        self.assertEqual("# Del equipo\n", (self.proyecto / "AGENTS.md").read_text(encoding="utf-8"))

    def test_reconoce_la_marca_de_versiones_anteriores(self) -> None:
        anterior = "<!-- Generado por devkit desde la configuración central; no se edita aquí. -->"
        escribir(self.proyecto / "AGENTS.md", anterior + "\nviejo\n")

        agents_md.ejecutar("apply", "demo", self.configuracion())

        texto = (self.proyecto / "AGENTS.md").read_text(encoding="utf-8")
        self.assertTrue(texto.startswith(agents_md.MARCA))

    def test_retirar_quita_lo_generado_y_deja_lo_ajeno(self) -> None:
        agents_md.ejecutar("apply", "demo", self.configuracion())
        escribir(self.proyecto / ".agents/skills/ajena/SKILL.md")

        agents_md.retirar("demo", self.configuracion())

        self.assertFalse((self.proyecto / "AGENTS.md").exists())
        self.assertFalse((self.proyecto / ".agents/rules").exists())
        self.assertTrue((self.proyecto / ".agents/skills/ajena/SKILL.md").exists())


class AgentsGlobalTest(Repositorio):
    def test_incluye_las_reglas_core_y_indexa_las_que_tienen_ruta(self) -> None:
        agents_md.ejecutar("apply", "global", self.configuracion())

        texto = (self.home / ".codex/AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("Sin relleno.", texto)
        self.assertNotIn("# Config", texto)
        self.assertIn("`**/AGENTS.md` → `", texto)
        self.assertTrue((self.home / ".agents/skills/testing-changes/SKILL.md").exists())
        self.assertFalse(agents_md.ejecutar("status", "global", self.configuracion()))

    def test_no_toca_las_skills_de_terceros(self) -> None:
        escribir(self.home / ".agents/skills/aws-cdk/SKILL.md", "tercero")

        agents_md.ejecutar("apply", "global", self.configuracion())
        agents_md.retirar("global", self.configuracion())

        self.assertEqual("tercero", (self.home / ".agents/skills/aws-cdk/SKILL.md").read_text(encoding="utf-8"))
        self.assertFalse((self.home / ".agents/skills/testing-changes").exists())


if __name__ == "__main__":
    unittest.main()
