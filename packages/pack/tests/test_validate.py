import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack/global/skills/configuring-ai-setup/scripts"))
import validate

CORE = "# 00. Conducta\n\nDIRECTIVA: directa.\n"


class CopiaDeCoreTest(unittest.TestCase):
    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        self.global_ = raiz / "home"
        self.copia = raiz / "proyecto/.claude/rules/core/00-core-philosophy.md"
        for ruta in (self.global_ / "rules/core/00-core-philosophy.md", self.copia):
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_text(CORE, encoding="utf-8")
        validate.errores.clear()
        validate.avisos.clear()

    def test_la_copia_literal_de_core_en_un_proyecto_compartido_es_valida(self) -> None:
        with mock.patch.object(validate, "GLOBAL", self.global_):
            validate.validar_regla(self.copia, ["app/Models/User.php"], es_global=False)

        self.assertEqual([], validate.errores)
        self.assertEqual([], validate.avisos)


TESTING = '---\npaths:\n  - "tests/**"\n---\n\n# Pruebas\n\nDIRECTIVA: con prueba.\n'
SKILL = "---\nname: testing-changes\ndescription: Prueba.\n---\n\n# Probar\n\nAdaptación en `project/testing.md`.\n"


class BaseEnProyectoSinCodigoTest(unittest.TestCase):
    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        self.global_ = self.raiz / "home"
        self.proyecto = self.raiz / "docs-repo"
        for base in (self.global_, self.proyecto / ".claude"):
            (base / "rules/tech").mkdir(parents=True)
            (base / "rules/tech/testing.md").write_text(TESTING, encoding="utf-8")
            (base / "skills/testing-changes").mkdir(parents=True)
            (base / "skills/testing-changes/SKILL.md").write_text(SKILL, encoding="utf-8")
        validate.errores.clear()
        validate.avisos.clear()

    def test_la_copia_de_una_regla_global_sin_archivos_no_es_error(self) -> None:
        with mock.patch.object(validate, "GLOBAL", self.global_):
            validate.validar_regla(self.proyecto / ".claude/rules/tech/testing.md", ["adr/0001.md"], es_global=False)

        self.assertEqual([], validate.errores)

    def test_una_regla_del_stack_sin_archivos_es_aviso_con_la_salida(self) -> None:
        regla = self.proyecto / ".claude/rules/tech/react.md"
        regla.write_text('---\npaths:\n  - "src/**/*.tsx"\n---\n\n# React\n', encoding="utf-8")

        with mock.patch.object(validate, "GLOBAL", self.global_):
            validate.validar_regla(regla, ["package.json"], es_global=False)

        self.assertEqual([], validate.errores)
        self.assertEqual(1, len(validate.avisos))
        self.assertIn('menos = ["react"]', validate.avisos[0])

    def test_la_copia_de_una_skill_global_no_exige_las_reglas_del_proyecto(self) -> None:
        with mock.patch.object(validate, "GLOBAL", self.global_):
            validate.validar_referencias(self.proyecto, validate.referentes_del_proyecto(self.proyecto))

        self.assertEqual([], validate.errores)


class CarpetasIgnoradasTest(unittest.TestCase):
    @unittest.skipUnless(sys.platform == "win32", "la unión de carpetas es de Windows")
    def test_no_entra_en_node_modules_aunque_tenga_un_enlace_roto(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        (raiz / "src").mkdir()
        (raiz / "src/app.ts").write_text("x", encoding="utf-8")
        destino = raiz / "fuera"
        (destino / "sub").mkdir(parents=True)
        (raiz / "node_modules/.pnpm").mkdir(parents=True)
        subprocess.run(["cmd", "/c", "mklink", "/J", str(raiz / "node_modules/.pnpm/roto"), str(destino)],
                       check=True, capture_output=True)
        shutil.rmtree(destino)

        self.assertEqual(["src/app.ts"], validate.archivos_del_proyecto(raiz))


class TopeDeCostoTest(unittest.TestCase):
    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        regla = self.raiz / ".claude/rules/project/grande.md"
        regla.parent.mkdir(parents=True)
        regla.write_text("x" * 40_000, encoding="utf-8")
        validate.errores.clear()

    def test_una_muestra_sobre_el_tope_es_error(self) -> None:
        with mock.patch.object(validate, "GLOBAL", self.raiz / "home"):
            validate.revisar_tope(self.raiz, ["app/x.py"], 5_000, [])

        self.assertEqual(1, len(validate.errores))
        self.assertIn("app/x.py", validate.errores[0])

    def test_bajo_el_tope_no_es_error(self) -> None:
        with mock.patch.object(validate, "GLOBAL", self.raiz / "home"):
            validate.revisar_tope(self.raiz, ["app/x.py"], 50_000, [])

        self.assertEqual([], validate.errores)


class BaseDelRepositorioTest(unittest.TestCase):
    """En CI no hay ~/.claude: se valida la base y la biblioteca del repositorio."""

    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        larga = "# Larga\n" + "linea\n" * (validate.MAX_LINEAS_REGLA + 5)
        for ruta in (self.raiz / "global/rules/tech/larga.md", self.raiz / "library/tech/backend/otra.md"):
            ruta.parent.mkdir(parents=True)
            ruta.write_text(larga, encoding="utf-8")
        validate.errores.clear()
        validate.avisos.clear()

    def test_base_valida_las_reglas_de_la_carpeta_dada(self) -> None:
        with mock.patch.object(sys, "argv", ["validate.py", "--base", str(self.raiz / "global"), str(self.raiz)]):
            validate.main()

        self.assertTrue(any("larga.md" in e for e in validate.errores))

    def test_biblioteca_valida_sus_reglas_sin_exigir_archivos(self) -> None:
        argv = ["validate.py", "--base", str(self.raiz / "global"), "--biblioteca", str(self.raiz / "library"),
                str(self.raiz)]
        with mock.patch.object(sys, "argv", argv):
            validate.main()

        self.assertTrue(any("otra.md" in e and "líneas" in e for e in validate.errores))
        self.assertFalse(any("no coincide" in e for e in validate.errores))


if __name__ == "__main__":
    unittest.main()


class ProyectoAutocontenidoTest(unittest.TestCase):
    """Quien clona un proyecto compartido no tiene la máquina de quien lo configuró."""

    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        (self.raiz / ".claude/rules/project").mkdir(parents=True)
        validate.errores.clear()
        validate.avisos.clear()

    def compartido(self) -> None:
        (self.raiz / ".claude/rules/core").mkdir(parents=True)
        (self.raiz / ".claude/rules/core/00-core-philosophy.md").write_text(CORE, encoding="utf-8")

    def test_una_ruta_de_la_maquina_en_claude_md_es_error(self) -> None:
        self.compartido()
        (self.raiz / "CLAUDE.md").write_text("Su versión vive en `C:/dev/central`.\n", encoding="utf-8")

        validate.validar_autocontenido(self.raiz)

        self.assertEqual(1, len(validate.errores))
        self.assertIn("CLAUDE.local.md", validate.errores[0])

    def test_nombrar_la_sincronizacion_en_una_regla_del_proyecto_es_error(self) -> None:
        self.compartido()
        (self.raiz / ".claude/rules/project/architecture.md").write_text("Tras editar, `sync.py guardar`.\n",
                                                                         encoding="utf-8")

        validate.validar_autocontenido(self.raiz)

        self.assertEqual(1, len(validate.errores))

    def test_nombrar_el_comando_devkit_en_una_regla_del_proyecto_es_error(self) -> None:
        self.compartido()
        (self.raiz / ".claude/rules/project/architecture.md").write_text("Tras editar, `devkit pull`.\n",
                                                                         encoding="utf-8")

        validate.validar_autocontenido(self.raiz)

        self.assertEqual(1, len(validate.errores))

    def test_una_url_y_una_ruta_del_repositorio_son_validas(self) -> None:
        self.compartido()
        (self.raiz / "CLAUDE.md").write_text("Guía en https://abitech.dev/blog y en `docs/guias/despliegue.md`.\n",
                                             encoding="utf-8")

        validate.validar_autocontenido(self.raiz)

        self.assertEqual([], validate.errores)

    def test_el_proyecto_privado_puede_nombrar_su_maquina(self) -> None:
        (self.raiz / "CLAUDE.md").write_text("Su versión vive en `C:/dev/central`.\n", encoding="utf-8")

        validate.validar_autocontenido(self.raiz)

        self.assertEqual([], validate.errores)


class LineaLargaTest(unittest.TestCase):
    def setUp(self) -> None:
        self.regla = Path(tempfile.mkdtemp()) / "proyecto/.claude/rules/project/domain.md"
        self.regla.parent.mkdir(parents=True)
        validate.errores.clear()
        validate.avisos.clear()

    def escribir(self, cuerpo: str) -> None:
        patron = "a" * 90
        lineas = ["---", "paths:", f'  - "{patron}/**"', "---", "", "# Dominio", "", "DIRECTIVA: corta.", "", cuerpo, ""]
        self.regla.write_text("\n".join(lineas), encoding="utf-8")

    def test_una_linea_de_prosa_de_mas_de_80_caracteres_es_aviso(self) -> None:
        self.escribir("1. **Larga.** " + "palabra " * 12)

        validate.validar_lineas(self.regla)

        self.assertEqual(1, len(validate.avisos))
        self.assertIn("80", validate.avisos[0])

    def test_tablas_codigo_y_frontmatter_no_cuentan(self) -> None:
        self.escribir("| " + "celda " * 20 + "|\n\n```bash\n" + "comando " * 15 + "\n```")

        validate.validar_lineas(self.regla)

        self.assertEqual([], validate.avisos)
