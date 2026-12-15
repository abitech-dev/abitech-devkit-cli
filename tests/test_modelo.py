import unittest

from test_agents_md import Repositorio, escribir

from abitech_devkit import modelo
from abitech_devkit.modelo import Regla


class ReglaTest(Repositorio):
    def test_separa_las_rutas_del_cuerpo(self) -> None:
        regla = Regla.leer("core/06-config.md", self.raiz / "global/rules/core/06-config.md")

        self.assertEqual(("**/AGENTS.md",), regla.rutas)
        self.assertEqual("# Config\n", regla.cuerpo)

    def test_sin_frontmatter_vale_en_cualquier_tarea(self) -> None:
        regla = Regla.leer("core/00-conducta.md", self.raiz / "global/rules/core/00-conducta.md")

        self.assertEqual((), regla.rutas)
        self.assertEqual("# Conducta\n\nSin relleno.\n", regla.cuerpo)


class ModeloDeLaBaseTest(Repositorio):
    def test_lleva_las_reglas_y_las_skills_de_global(self) -> None:
        base = modelo.de_la_base(self.configuracion())

        self.assertEqual(["core/00-conducta.md", "core/06-config.md"], [r.clave for r in base.reglas])
        self.assertEqual(["testing-changes"], [s.nombre for s in base.skills])
        self.assertEqual({"SKILL.md": self.raiz / "global/skills/testing-changes/SKILL.md"}, base.skills[0].archivos)
        self.assertEqual("", base.instrucciones)

    def test_hooks_y_subagentes_no_entran(self) -> None:
        escribir(self.raiz / "global/hooks/formato.py")
        configuracion = self.configuracion()
        configuracion["global"]["rutas"].append("hooks")

        self.assertEqual(2, len(modelo.de_la_base(configuracion).reglas))


class ModeloDelProyectoTest(Repositorio):
    def test_suma_la_biblioteca_lo_propio_y_su_claude_md(self) -> None:
        escribir(self.raiz / "projects/demo/.claude/skills/agendar/SKILL.md")

        proyecto = modelo.del_proyecto(self.configuracion(), "demo")

        self.assertEqual(["tech/laravel.md", "project/domain/citas.md"], [r.clave for r in proyecto.reglas])
        self.assertEqual(["creating-laravel-endpoints", "agendar"], [s.nombre for s in proyecto.skills])
        self.assertEqual("# Demo\n\nComandos del proyecto.\n", proyecto.instrucciones)

    def test_sin_claude_md_no_lleva_instrucciones(self) -> None:
        (self.raiz / "projects/demo/CLAUDE.md").unlink()

        self.assertEqual("", modelo.del_proyecto(self.configuracion(), "demo").instrucciones)


if __name__ == "__main__":
    unittest.main()
