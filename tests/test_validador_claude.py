import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from abitech_devkit.adaptadores import validador_claude as validador


def escribir(ruta: Path, texto: str = "x") -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


CORE = "# 00. Conducta\n\nDIRECTIVA: directa.\n"
TESTING = '---\npaths:\n  - "tests/**"\n---\n\n# Pruebas\n\nDIRECTIVA: con prueba.\n'
SKILL = ("---\nname: testing-changes\ndescription: Prueba un cambio. Usar al probar.\n---\n\n"
         "# Probar\n\nAdaptación en `project/testing.md`.\n")


class Proyecto(unittest.TestCase):
    """Una capa de la base, la carpeta global de la máquina y un proyecto."""

    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp()).resolve()
        self.capa = self.raiz / "central/global"
        self.home = self.raiz / "home"
        self.proyecto = self.raiz / "proyecto"
        self.proyecto.mkdir()

    def base(self) -> dict[str, Path]:
        return {r.relative_to(self.capa).as_posix(): r for r in sorted(self.capa.rglob("*")) if r.is_file()}

    def excluir_la_base(self, *carpetas: str) -> None:
        """Lo que `apply` deja en un compartido para no cargar dos veces la base."""
        home = self.home.as_posix().split(":", 1)[-1]
        escribir(self.proyecto / ".claude/settings.local.json",
                 json.dumps({"claudeMdExcludes": [f"**{home}/rules/{c}/**" for c in carpetas]}))

    def validar(self, **opciones: Any) -> validador.Informe:
        return validador.validar_proyecto(self.proyecto, self.base(), home=self.home, **opciones)


class CopiasDeLaBaseTest(Proyecto):
    def test_la_copia_literal_de_core_en_un_compartido_es_valida(self) -> None:
        escribir(self.capa / "rules/core/00-core-philosophy.md", CORE)
        escribir(self.proyecto / ".claude/rules/core/00-core-philosophy.md", CORE)
        self.excluir_la_base("core")

        informe = self.validar(compartido=True)

        self.assertEqual(([], []), (informe.errores, informe.avisos))

    def test_la_copia_de_una_regla_de_la_base_sin_archivos_no_es_error(self) -> None:
        escribir(self.capa / "rules/tech/testing.md", TESTING)
        escribir(self.proyecto / ".claude/rules/tech/testing.md", TESTING)
        escribir(self.proyecto / "adr/0001.md")
        self.excluir_la_base("tech")

        self.assertEqual([], self.validar(compartido=True).errores)

    def test_una_copia_distinta_de_la_base_lo_avisa(self) -> None:
        escribir(self.capa / "rules/core/00-core-philosophy.md", CORE)
        escribir(self.proyecto / ".claude/rules/core/00-core-philosophy.md", CORE + "\nEditada.\n")
        self.excluir_la_base("core")

        avisos = self.validar(compartido=True).avisos

        self.assertEqual(1, len(avisos))
        self.assertIn("difiere de la base de su organización", avisos[0])

    def test_una_copia_sin_claude_md_excludes_carga_dos_veces(self) -> None:
        escribir(self.capa / "rules/core/00-core-philosophy.md", CORE)
        escribir(self.proyecto / ".claude/rules/core/00-core-philosophy.md", CORE)

        avisos = self.validar(compartido=True).avisos

        self.assertTrue(any("se carga dos veces" in a for a in avisos), avisos)

    def test_la_copia_de_una_skill_de_la_base_no_exige_las_reglas_del_proyecto(self) -> None:
        escribir(self.capa / "skills/testing-changes/SKILL.md", SKILL)
        escribir(self.proyecto / ".claude/skills/testing-changes/SKILL.md", SKILL)

        self.assertEqual([], self.validar(compartido=True).errores)

    def test_una_skill_copiada_y_desfasada_lo_avisa(self) -> None:
        escribir(self.capa / "skills/testing-changes/SKILL.md", SKILL)
        escribir(self.capa / "skills/testing-changes/scripts/correr.py", "print(1)\n")
        escribir(self.proyecto / ".claude/skills/testing-changes/SKILL.md", SKILL)

        avisos = self.validar(compartido=True).avisos

        self.assertTrue(any("scripts/correr.py: copia del proyecto desfasada" in a for a in avisos), avisos)

    def test_la_copia_no_se_compara_con_la_carpeta_global_de_la_maquina(self) -> None:
        escribir(self.capa / "rules/core/00-core-philosophy.md", CORE)
        escribir(self.home / "rules/core/00-core-philosophy.md", "# Otra base\n")
        escribir(self.proyecto / ".claude/rules/core/00-core-philosophy.md", CORE)
        self.excluir_la_base("core")

        self.assertEqual([], self.validar(compartido=True).avisos)


class LoPropioDeLaMaquinaTest(Proyecto):
    """Las reglas y el `CLAUDE.md` personales de la carpeta global también cargan."""

    def test_una_regla_personal_sin_paths_lo_avisa(self) -> None:
        escribir(self.home / "rules/mias/tablas.md", "# Tablas\n\nPocas columnas.\n")

        avisos = self.validar().avisos

        self.assertEqual(1, len(avisos))
        self.assertIn("mias/tablas.md: sin paths", avisos[0])

    def test_suma_al_costo_lo_personal_y_no_la_copia_vieja_de_la_base(self) -> None:
        escribir(self.capa / "rules/core/00-core-philosophy.md", CORE)
        escribir(self.home / "rules/core/00-core-philosophy.md", "# Otra base\n")
        escribir(self.home / "rules/mias/tablas.md", "---\npaths:\n  - \"**/*.md\"\n---\n\n# Tablas\n")
        escribir(self.home / "CLAUDE.md", "# Preferencias\n")

        costo = self.validar(muestras=["docs/a.md"]).costos[0]

        self.assertIn(": 3 archivos", costo)


class OtrasOrganizacionesTest(Proyecto):
    """La carpeta global reúne las bases de todas; cada proyecto valida solo la suya."""

    def setUp(self) -> None:
        super().setUp()
        self.larga = "# Larga\n" + "línea\n" * 205
        self.de_otra = self.raiz / "otra/global/rules/core/99-otra.md"
        escribir(self.de_otra, self.larga)

    def de_la_maquina(self) -> dict[str, Path]:
        return {**self.base(), "rules/core/99-otra.md": self.de_otra}

    def test_la_base_de_otra_organizacion_no_se_valida_pero_cuesta(self) -> None:
        escribir(self.home / "rules/core/99-otra.md", self.larga)

        informe = self.validar(base_de_la_maquina=self.de_la_maquina(), muestras=["app/x.py"])

        self.assertEqual(([], []), (informe.errores, informe.avisos))
        self.assertIn(": 1 archivo,", informe.costos[0])

    def test_la_base_de_otra_organizacion_editada_no_se_valida(self) -> None:
        escribir(self.home / "rules/core/99-otra.md", self.larga + "editada\n")

        self.assertEqual([], self.validar(base_de_la_maquina=self.de_la_maquina()).errores)

    def test_una_regla_de_su_base_editada_en_la_maquina_se_valida(self) -> None:
        escribir(self.capa / "rules/core/05-seguridad.md", CORE)
        escribir(self.home / "rules/core/05-seguridad.md", self.larga)

        errores = self.validar().errores

        self.assertEqual(1, len(errores))
        self.assertIn("home/rules/core/05-seguridad.md: 207 líneas", errores[0])


class ReglasDelProyectoTest(Proyecto):
    def test_una_regla_del_stack_sin_archivos_es_aviso_con_la_salida(self) -> None:
        escribir(self.proyecto / ".claude/rules/tech/react.md", '---\npaths:\n  - "src/**/*.tsx"\n---\n\n# React\n')
        escribir(self.proyecto / "package.json", "{}")

        informe = self.validar()

        self.assertEqual([], informe.errores)
        self.assertEqual(1, len(informe.avisos))
        self.assertIn('menos = ["react"]', informe.avisos[0])

    def test_un_patron_propio_sin_archivos_es_error(self) -> None:
        escribir(self.proyecto / ".claude/rules/project/domain.md", '---\npaths:\n  - "app/**"\n---\n\n# Dominio\n')

        errores = self.validar().errores

        self.assertEqual(1, len(errores))
        self.assertIn("«app/**» no coincide", errores[0])

    def test_una_referencia_a_una_regla_de_la_base_no_es_error(self) -> None:
        escribir(self.capa / "rules/tech/testing.md", TESTING)
        escribir(self.proyecto / ".claude/rules/tech/python-testing.md",
                 '---\npaths:\n  - "**/*.py"\n---\n\n# Pruebas\n\nAmplía `tech/testing.md`.\n')
        escribir(self.proyecto / "app.py")

        self.assertEqual([], self.validar().errores)

    def test_una_referencia_rota_es_error(self) -> None:
        escribir(self.proyecto / "CLAUDE.md", "# Proyecto\n\nVer `tech/inexistente.md`.\n")

        errores = self.validar().errores

        self.assertEqual(1, len(errores))
        self.assertIn("«tech/inexistente.md», que no existe", errores[0])

    def test_un_claude_md_largo_es_error(self) -> None:
        escribir(self.proyecto / "CLAUDE.md", "# Proyecto\n" + "línea\n" * validador.MAX_LINEAS_CLAUDE_MD)

        self.assertIn("máximo 200", self.validar().errores[0])

    def test_un_nombre_fuera_de_convencion_es_error(self) -> None:
        escribir(self.proyecto / ".claude/rules/project/Dominio.md", "# Dominio\n")

        self.assertTrue(any("Dominio.md: nombre fuera de convención" in e for e in self.validar().errores))

    def test_una_skill_sin_description_es_error(self) -> None:
        escribir(self.proyecto / ".claude/skills/desplegar/SKILL.md", "---\nname: desplegar\n---\n\n# Desplegar\n")

        self.assertTrue(any("falta description" in e for e in self.validar().errores))


class HooksTest(Proyecto):
    def hooks(self, *argumentos: str) -> None:
        escribir(self.proyecto / ".claude/settings.json", json.dumps({"hooks": {"PreToolUse": [
            {"matcher": "Bash|PowerShell", "hooks": [{"type": "command", "command": "python", "args": list(argumentos)}]},
        ]}}))

    def test_un_script_que_no_existe_es_error(self) -> None:
        self.hooks("${CLAUDE_PROJECT_DIR}/.claude/hooks/falta.py")

        self.assertIn("falta.py, que no existe", self.validar().errores[0])

    def test_la_variable_sin_llaves_es_error(self) -> None:
        escribir(self.proyecto / ".claude/hooks/revisar.py")
        self.hooks("$CLAUDE_PROJECT_DIR/.claude/hooks/revisar.py")

        self.assertTrue(any("sin llaves" in e for e in self.validar().errores))

    def test_un_script_presente_es_valido(self) -> None:
        escribir(self.proyecto / ".claude/hooks/revisar.py")
        self.hooks("${CLAUDE_PROJECT_DIR}/.claude/hooks/revisar.py")

        self.assertEqual(([], []), (self.validar().errores, self.validar().avisos))


class TopeDeCostoTest(Proyecto):
    def setUp(self) -> None:
        super().setUp()
        escribir(self.proyecto / ".claude/rules/project/grande.md", "x" * 40_000)

    def test_una_muestra_sobre_el_tope_es_error(self) -> None:
        informe = self.validar(muestras=["app/x.py"], tope=5_000)

        self.assertEqual(1, len([e for e in informe.errores if "app/x.py" in e]))
        self.assertIn("costo al tocar app/x.py", informe.costos[0])

    def test_bajo_el_tope_no_es_error(self) -> None:
        informe = self.validar(muestras=["app/x.py"], tope=50_000)

        self.assertFalse(any("app/x.py" in e for e in informe.errores))

    def test_suma_la_base_que_no_excluye_el_proyecto(self) -> None:
        escribir(self.capa / "rules/core/00-grande.md", "x" * 40_000)

        informe = self.validar(muestras=["app/x.py"], tope=15_000)

        self.assertIn("2 archivos", informe.costos[0])


class TopeCalibradoTest(Proyecto):
    """El tope en tokens reales deja cada archivo del lado donde quedaba con 20k a 3,5 bytes."""

    def errores_con(self, peso: int) -> list[str]:
        escribir(self.proyecto / ".claude/rules/project/grande.md", "x" * peso)
        return [e for e in self.validar(muestras=["app/x.py"]).errores if "app/x.py" in e]

    def test_justo_bajo_el_tope_anterior_sigue_valido(self) -> None:
        self.assertEqual([], self.errores_con(69_600))

    def test_justo_sobre_el_tope_anterior_sigue_siendo_error(self) -> None:
        self.assertEqual(1, len(self.errores_con(70_400)))


class ProyectoAutocontenidoTest(Proyecto):
    """Quien clona un proyecto compartido no tiene la máquina de quien lo configuró."""

    def errores(self, compartido: bool = True) -> list[str]:
        return [e for e in self.validar(compartido=compartido, central="acme-devkit-config").errores
                if "no viaja" in e]

    def test_una_ruta_de_la_maquina_en_claude_md_es_error(self) -> None:
        escribir(self.proyecto / "CLAUDE.md", "Su versión vive en `C:/dev/central`.\n")

        errores = self.errores()

        self.assertEqual(1, len(errores))
        self.assertIn("CLAUDE.local.md", errores[0])

    def test_nombrar_el_repositorio_central_es_error(self) -> None:
        escribir(self.proyecto / "CLAUDE.md", "Se guarda en acme-devkit-config.\n")

        self.assertEqual(1, len(self.errores()))

    def test_un_central_de_nombre_comun_no_se_busca(self) -> None:
        escribir(self.proyecto / "CLAUDE.md", "La configuración vive en `config/app.php`.\n")

        errores = self.validar(compartido=True, central="config").errores

        self.assertEqual([], [e for e in errores if "no viaja" in e])

    def test_nombrar_el_comando_devkit_en_una_regla_del_proyecto_es_error(self) -> None:
        escribir(self.proyecto / ".claude/rules/project/architecture.md", "# Arquitectura\n\nTras editar, `devkit save`.\n")

        self.assertEqual(1, len(self.errores()))

    def test_una_url_y_una_ruta_del_repositorio_son_validas(self) -> None:
        escribir(self.proyecto / "CLAUDE.md", "Guía en https://acme.dev/blog y en `docs/guias/despliegue.md`.\n")

        self.assertEqual([], self.errores())

    def test_el_proyecto_privado_puede_nombrar_su_maquina(self) -> None:
        escribir(self.proyecto / "CLAUDE.md", "Su versión vive en `C:/dev/central`.\n")

        self.assertEqual([], self.errores(compartido=False))


class CarpetasIgnoradasTest(unittest.TestCase):
    @unittest.skipUnless(sys.platform == "win32", "la unión de carpetas es de Windows")
    def test_no_entra_en_node_modules_aunque_tenga_un_enlace_roto(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        escribir(raiz / "src/app.ts")
        destino = raiz / "fuera"
        (destino / "sub").mkdir(parents=True)
        (raiz / "node_modules/.pnpm").mkdir(parents=True)
        subprocess.run(["cmd", "/c", "mklink", "/J", str(raiz / "node_modules/.pnpm/roto"), str(destino)],
                       check=True, capture_output=True)
        shutil.rmtree(destino)

        self.assertEqual(["src/app.ts"], validador.archivos_del_proyecto(raiz))


class BaseTest(unittest.TestCase):
    """Sin carpeta global en la CI, se validan la base y la biblioteca de las capas."""

    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp()).resolve()
        self.larga = "# Larga\n" + "linea\n" * (validador.MAX_LINEAS_REGLA + 5)

    def test_una_regla_larga_de_la_base_es_error(self) -> None:
        escribir(self.raiz / "global/rules/tech/larga.md", self.larga)

        informe = validador.validar_base({"rules/tech/larga.md": self.raiz / "global/rules/tech/larga.md"}, {})

        self.assertTrue(any("larga.md" in e and "líneas" in e for e in informe.errores))

    def test_la_biblioteca_se_valida_sin_exigir_archivos(self) -> None:
        regla = self.raiz / "library/tech/backend/otra.md"
        escribir(regla, '---\npaths:\n  - "app/**"\n---\n\n' + self.larga)

        informe = validador.validar_base({}, {"rules/tech/otra.md": regla})

        self.assertTrue(any("otra.md" in e and "líneas" in e for e in informe.errores))
        self.assertFalse(any("no coincide" in e for e in informe.errores))

    def test_un_hook_de_la_base_sin_su_script_es_error(self) -> None:
        ajustes = self.raiz / "agents/claude/settings.json"
        escribir(self.raiz / "global/hooks/presente.py")
        escribir(ajustes, json.dumps({"hooks": {"PostToolUse": [{"matcher": "Edit|Write", "hooks": [
            {"type": "command", "command": "python", "args": ["{CLAUDE_HOME}/hooks/presente.py"]},
            {"type": "command", "command": "python", "args": ["{CLAUDE_HOME}/hooks/falta.py"]},
        ]}]}}))

        informe = validador.validar_base({"hooks/presente.py": self.raiz / "global/hooks/presente.py"}, {},
                                         ajustes=ajustes, marca="{CLAUDE_HOME}")

        self.assertEqual(1, len(informe.errores))
        self.assertIn("hooks/falta.py, que no existe", informe.errores[0])

    def test_una_regla_de_la_base_editada_en_la_maquina_se_valida(self) -> None:
        escribir(self.raiz / "global/rules/core/05.md", CORE)
        escribir(self.raiz / "home/rules/core/05.md", self.larga)

        informe = validador.validar_base({"rules/core/05.md": self.raiz / "global/rules/core/05.md"}, {},
                                         home=self.raiz / "home")

        self.assertEqual(1, len(informe.errores))
        self.assertIn("home/rules/core/05.md", informe.errores[0])

    def test_un_hook_de_la_base_con_ruta_absoluta_existente_es_valido(self) -> None:
        script, ajustes = self.raiz / "herramientas/revisar.py", self.raiz / "agents/claude/settings.json"
        escribir(script)
        escribir(ajustes, json.dumps({"hooks": {"PostToolUse": [{"matcher": "Edit|Write", "hooks": [
            {"type": "command", "command": "python", "args": [script.as_posix()]},
        ]}]}}))

        informe = validador.validar_base({}, {}, ajustes=ajustes, marca="{CLAUDE_HOME}")

        self.assertEqual([], informe.errores)

    def test_una_regla_de_core_sin_paths_no_avisa(self) -> None:
        escribir(self.raiz / "global/rules/core/00-conducta.md", CORE)

        informe = validador.validar_base({"rules/core/00-conducta.md": self.raiz / "global/rules/core/00-conducta.md"}, {})

        self.assertEqual(([], []), (informe.errores, informe.avisos))


if __name__ == "__main__":
    unittest.main()
