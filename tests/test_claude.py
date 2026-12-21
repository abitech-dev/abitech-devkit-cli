import hashlib
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from test_biblioteca import como_cargada

from abitech_devkit import (
    adaptadores,
    biblioteca,
    config,
)
from abitech_devkit.adaptadores import claude
from abitech_devkit.errores import DevkitError


def escribir(ruta: Path, texto: str = "x") -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


class CopiarBaseTest(unittest.TestCase):
    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        self.global_ = self.raiz / "global"
        self.biblioteca = self.raiz / "library"
        self.proyecto = self.raiz / "proyecto"
        escribir(self.global_ / "rules/tech/testing.md")
        escribir(self.biblioteca / "tech/backend/laravel.md")
        escribir(self.proyecto / ".claude/rules/tech/laravel.md")
        self.configuracion = {"global": {"destino": str(self.raiz / "home"), "rutas": ["rules/tech"]},
                              "contexto": config.Contexto(self.raiz)}

    def test_conserva_las_reglas_del_stack_del_proyecto(self) -> None:
        claude.copiar_base(self.configuracion, self.proyecto)

        self.assertTrue((self.proyecto / ".claude/rules/tech/laravel.md").exists())
        self.assertTrue((self.proyecto / ".claude/rules/tech/testing.md").exists())

    def test_quita_la_copia_de_una_regla_global_retirada(self) -> None:
        escribir(self.proyecto / ".claude/rules/tech/retirada.md")
        claude.copiar_base(self.configuracion, self.proyecto)

        self.assertFalse((self.proyecto / ".claude/rules/tech/retirada.md").exists())

    def test_en_un_compartido_la_copia_de_la_base_no_cuenta_como_biblioteca(self) -> None:
        escribir(self.proyecto / ".claude/rules/tech/testing.md")
        self.configuracion["proyectos"] = {"demo": {"mas": ["laravel"]}}

        pendientes = claude.sincronizar_biblioteca(self.configuracion, "demo", self.proyecto, "status")

        self.assertEqual([], pendientes)


class ExclusionDeLaBaseTest(unittest.TestCase):
    """Un compartido no carga dos veces la base que ya lleva copiada."""

    def test_excluye_una_carpeta_y_una_regla_nombrada_por_archivo(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        escribir(raiz / "global/rules/core/00.md")
        escribir(raiz / "global/rules/tech/testing.md")
        home = raiz / "home"
        configuracion = {"global": {"destino": str(home), "rutas": ["rules/core", "rules/tech/testing.md"]},
                         "contexto": config.Contexto(raiz)}

        claude.copiar_base(configuracion, raiz / "proyecto")

        prefijo = f"**{home.resolve().as_posix().split(':', 1)[-1]}"
        self.assertEqual([f"{prefijo}/rules/core/**", f"{prefijo}/rules/tech/testing.md"],
                         config.leer_json(raiz / "proyecto/.claude/settings.local.json")["claudeMdExcludes"])


class PluginsDeLaBaseTest(unittest.TestCase):
    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        self.global_, self.proyecto = raiz / "global", raiz / "proyecto"
        self.plugins = {"enabledPlugins": {"frontend-design@claude-code-plugins": True},
                        "extraKnownMarketplaces": {"claude-code-plugins": {"source": {"source": "github"}}}}
        self.ajustes = raiz / "agents/claude/settings.json"
        config.escribir_json(self.ajustes, self.plugins)
        (self.proyecto / ".claude").mkdir(parents=True)
        self.configuracion = {"global": {"destino": str(raiz / "home"), "rutas": []},
                              "contexto": config.Contexto(raiz)}

    def ajustes_del_proyecto(self) -> dict:
        return config.leer_json(self.proyecto / ".claude/settings.json")

    def test_el_proyecto_compartido_recibe_los_plugins_de_la_base(self) -> None:
        claude.copiar_base(self.configuracion, self.proyecto)

        self.assertEqual(self.plugins, {k: self.ajustes_del_proyecto()[k] for k in self.plugins})

    def test_un_plugin_personal_no_llega_al_proyecto_compartido(self) -> None:
        personal = {"enabledPlugins": {"diagramas@diagramas": True},
                    "extraKnownMarketplaces": {"diagramas": {"source": {"source": "github"}}}}
        config.escribir_json(self.ajustes,
                             {clave: {**self.plugins[clave], **personal[clave]} for clave in self.plugins})
        self.configuracion["global"]["plugins_personales"] = ["diagramas@diagramas"]
        claude.copiar_base(self.configuracion, self.proyecto)

        self.assertEqual(self.plugins, {k: self.ajustes_del_proyecto()[k] for k in self.plugins})

    def test_el_proyecto_privado_los_deja_a_la_base_global(self) -> None:
        config.escribir_json(self.proyecto / ".claude/settings.json", {"permissions": {}, **self.plugins})
        claude.quitar_base(self.configuracion, self.proyecto)

        self.assertEqual({"permissions": {}}, self.ajustes_del_proyecto())


class HooksDelProyectoPrivadoTest(unittest.TestCase):
    def test_quita_los_hooks_de_la_base_y_conserva_los_propios(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        global_, proyecto = raiz / "global", raiz / "proyecto"
        escribir(global_ / "hooks/check_comments.py")

        def hook(script: str) -> dict:
            return {"type": "command", "command": "python",
                    "args": [f"${{CLAUDE_PROJECT_DIR}}/.claude/hooks/{script}"]}

        config.escribir_json(proyecto / ".claude/settings.json", {"hooks": {"PostToolUse": [
            {"matcher": "Edit|Write", "hooks": [hook("check_comments.py"), hook("remind_api_contract.py")]},
        ], "PreToolUse": [{"matcher": "Bash", "hooks": [hook("check_comments.py")]}]}})
        configuracion = {"global": {"destino": str(raiz / "home"), "rutas": []}, "contexto": config.Contexto(raiz)}
        claude.quitar_base(configuracion, proyecto)

        self.assertEqual({"PostToolUse": [{"matcher": "Edit|Write", "hooks": [hook("remind_api_contract.py")]}]},
                         config.leer_json(proyecto / ".claude/settings.json")["hooks"])


class RestaurarCompartidoTest(unittest.TestCase):
    def test_tras_aplicar_no_quedan_diferencias(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        central, proyecto = raiz / "central", raiz / "proyecto"
        config.escribir_json(central / "agents/claude/settings.json", {"enabledPlugins": {"diseno@mercado": True}})
        escribir(central / "projects/demo/CLAUDE.md")
        config.escribir_json(central / "projects/demo/.claude/settings.json", {"permissions": {}})
        proyecto.mkdir()
        configuracion = {"global": {"destino": str(raiz / "home"), "rutas": []},
                         "proyectos": {"demo": {"destino": str(proyecto), "modo": "compartido"}},
                         "contexto": config.Contexto(central)}
        salida = io.StringIO()
        with redirect_stdout(salida):
            claude.ejecutar("apply", "demo", configuracion)
        quedan = claude.ejecutar("status", "demo", configuracion)

        self.assertFalse(quedan)
        self.assertIn("demo: 2 archivos aplicados", salida.getvalue())

    def test_estado_avisa_de_la_copia_desfasada_de_la_base(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        central, proyecto = raiz / "central", raiz / "proyecto"
        escribir(central / "global/rules/core/06.md", "vieja")
        escribir(central / "projects/demo/CLAUDE.md")
        proyecto.mkdir()
        configuracion = {"global": {"destino": str(raiz / "home"), "rutas": ["rules/core"]},
                         "proyectos": {"demo": {"destino": str(proyecto), "modo": "compartido"}},
                         "contexto": config.Contexto(central)}
        claude.ejecutar("apply", "demo", configuracion)
        escribir(central / "global/rules/core/06.md", "nueva")
        quedan = claude.ejecutar("status", "demo", configuracion)

        self.assertTrue(quedan)


class RutasPersonalesTest(unittest.TestCase):
    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        self.central, self.proyecto = raiz / "central", raiz / "proyecto"
        escribir(self.central / "global/rules/core/00.md")
        escribir(self.central / "global/skills/tareas-internas/SKILL.md")
        escribir(self.central / "projects/demo/CLAUDE.md")
        self.proyecto.mkdir()
        self.configuracion = {
            "global": {"destino": str(raiz / "home"), "rutas": ["rules/core", "skills/tareas-internas"],
                       "rutas_personales": ["skills/tareas-internas"]},
            "proyectos": {"demo": {"destino": str(self.proyecto), "modo": "compartido"}},
            "contexto": config.Contexto(self.central)}

    def test_una_ruta_personal_no_llega_al_proyecto_compartido(self) -> None:
        claude.ejecutar("apply", "demo", self.configuracion)

        self.assertTrue((self.proyecto / ".claude/rules/core/00.md").exists())
        self.assertFalse((self.proyecto / ".claude/skills/tareas-internas").exists())
        self.assertFalse(claude.ejecutar("status", "demo", self.configuracion))

    def test_aplicar_quita_la_copia_que_ya_tenia_el_proyecto(self) -> None:
        escribir(self.proyecto / ".claude/skills/tareas-internas/SKILL.md")

        self.assertTrue(claude.ejecutar("status", "demo", self.configuracion))
        claude.ejecutar("apply", "demo", self.configuracion)

        self.assertFalse((self.proyecto / ".claude/skills/tareas-internas").exists())


class BasePropiaDeClaudeTest(unittest.TestCase):
    """Los subagentes y ajustes de Claude viven en agents/claude/, no en global/."""

    def test_aplicar_global_junta_global_y_agents_claude(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        central, home = raiz / "central", raiz / "home"
        home.mkdir()
        escribir(central / "global/rules/core/01.md", "regla")
        escribir(central / "agents/claude/agents/auditor.md", "subagente")
        config.escribir_json(central / "agents/claude/settings.json", {"permissions": {"deny": ["Read(x)"]}})
        configuracion = {"global": {"destino": str(home), "rutas": ["rules/core", "agents"],
                                    "claves_de_ajustes": ["permissions"]},
                         "contexto": config.Contexto(central)}
        claude.ejecutar("apply", "global", configuracion)
        quedan = claude.ejecutar("status", "global", configuracion)

        self.assertEqual("regla", (home / "rules/core/01.md").read_text(encoding="utf-8"))
        self.assertEqual("subagente", (home / "agents/auditor.md").read_text(encoding="utf-8"))
        self.assertEqual({"deny": ["Read(x)"]}, config.leer_json(home / "settings.json")["permissions"])
        self.assertFalse(quedan)


class EspejoGlobalTest(unittest.TestCase):
    """Otro `~/.claude` de la máquina, como el de WSL, recibe la misma base."""

    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp()).resolve()
        self.central, self.home, self.espejo = raiz / "central", raiz / "home", raiz / "espejo"
        self.home.mkdir()
        self.espejo.mkdir()
        escribir(self.central / "global/rules/core/01.md", "regla")
        config.escribir_json(self.central / "agents/claude/settings.json",
                             {"hooks": {"Stop": [{"command": f"python {claude.MARCA_HOME}/hooks/a.py"}]}})
        self.configuracion = {"global": {"destino": str(self.home), "rutas": ["rules/core"],
                                         "claves_de_ajustes": ["hooks"], "espejos": [str(self.espejo)]},
                              "contexto": config.Contexto(self.central)}

    def test_aplicar_global_llega_al_espejo_con_sus_rutas(self) -> None:
        claude.ejecutar("apply", "global", self.configuracion)

        self.assertEqual("regla", (self.espejo / "rules/core/01.md").read_text(encoding="utf-8"))
        comando = config.leer_json(self.espejo / "settings.json")["hooks"]["Stop"][0]["command"]
        self.assertEqual(f"python {self.espejo.as_posix()}/hooks/a.py", comando)
        self.assertFalse(claude.ejecutar("status", "global", self.configuracion))

    def test_estado_avisa_del_espejo_desfasado(self) -> None:
        claude.ejecutar("apply", "global", self.configuracion)
        escribir(self.espejo / "rules/core/01.md", "vieja")

        self.assertTrue(claude.ejecutar("status", "global", self.configuracion))

    def test_estado_informa_las_claves_de_ajustes_distintas(self) -> None:
        claude.ejecutar("apply", "global", self.configuracion)
        for carpeta in (self.home, self.espejo):
            config.escribir_json(carpeta / "settings.json", {"hooks": {}, "model": "opus"})
        salida = io.StringIO()

        with redirect_stdout(salida):
            quedan = claude.ejecutar("status", "global", self.configuracion)

        self.assertTrue(quedan)
        self.assertIn("global: 1 diferencia\n  distintos: settings.json (hooks)\n", salida.getvalue())
        self.assertIn(f"global en {self.espejo.as_posix()}: 1 diferencia\n  distintos: settings.json (hooks)\n",
                      salida.getvalue())

    def test_guardar_no_trae_nada_del_espejo(self) -> None:
        claude.ejecutar("apply", "global", self.configuracion)
        escribir(self.espejo / "rules/core/01.md", "editada en el espejo")

        claude.ejecutar("save", "global", self.configuracion)

        self.assertEqual("regla", (self.central / "global/rules/core/01.md").read_text(encoding="utf-8"))

    def test_en_wsl_los_hooks_usan_la_ruta_de_linux(self) -> None:
        self.assertEqual("/home/persona/.claude",
                         claude.ruta_para_hooks(Path("//wsl.localhost/Ubuntu/home/persona/.claude")))


def solo_python3(programa: str) -> str | None:
    """`shutil.which` de un Linux sin el paquete python-is-python3."""
    return "/usr/bin/python3" if programa == "python3" else None


class PythonDeLosHooksTest(unittest.TestCase):
    """Donde solo existe `python3`, los hooks de la máquina lo usan."""

    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp()).resolve()
        self.central, self.home, self.proyecto = raiz / "central", raiz / "home", raiz / "proyecto"
        self.home.mkdir()
        escribir(self.central / "global/hooks/a.py", "print()\n")
        self.guardados = {"hooks": {"Stop": [{"hooks": [
            {"type": "command", "command": "python", "args": [f"{claude.MARCA_HOME}/hooks/a.py"]}]}]}}
        config.escribir_json(self.central / "agents/claude/settings.json", self.guardados)
        self.configuracion = {"global": {"destino": str(self.home), "rutas": ["hooks"], "claves_de_ajustes": ["hooks"]},
                              "contexto": config.Contexto(self.central)}
        sin_python = mock.patch("shutil.which", side_effect=solo_python3)
        sin_python.start()
        self.addCleanup(sin_python.stop)

    def comando(self, ajustes: Path) -> str:
        return str(config.leer_json(ajustes)["hooks"]["Stop"][0]["hooks"][0]["command"])

    def test_el_global_usa_python3_y_queda_sin_diferencias(self) -> None:
        with redirect_stdout(io.StringIO()):
            claude.ejecutar("apply", "global", self.configuracion)
            quedan = claude.ejecutar("status", "global", self.configuracion)

        self.assertEqual("python3", self.comando(self.home / "settings.json"))
        self.assertFalse(quedan)

    def test_guardar_el_global_conserva_python_en_el_repositorio(self) -> None:
        with redirect_stdout(io.StringIO()):
            claude.ejecutar("apply", "global", self.configuracion)
            claude.ejecutar("save", "global", self.configuracion)

        self.assertEqual(self.guardados, config.leer_json(self.central / "agents/claude/settings.json"))

    def test_un_hook_en_forma_de_shell_tambien_usa_python3(self) -> None:
        hook = self.guardados["hooks"]["Stop"][0]["hooks"][0]
        hook["command"] = f"python {claude.MARCA_HOME}/hooks/a.py"
        del hook["args"]
        config.escribir_json(self.central / "agents/claude/settings.json", self.guardados)

        with redirect_stdout(io.StringIO()):
            claude.ejecutar("apply", "global", self.configuracion)
            quedan = claude.ejecutar("status", "global", self.configuracion)
            claude.ejecutar("save", "global", self.configuracion)

        self.assertTrue(self.comando(self.home / "settings.json").startswith("python3 "))
        self.assertFalse(quedan)
        self.assertEqual(self.guardados, config.leer_json(self.central / "agents/claude/settings.json"))

    def test_un_compartido_conserva_python_para_todo_el_equipo(self) -> None:
        claude.copiar_base(self.configuracion, self.proyecto)

        self.assertEqual("python", self.comando(self.proyecto / ".claude/settings.json"))


class AgentesActivosTest(unittest.TestCase):
    def test_sin_declarar_solo_claude(self) -> None:
        configuracion = {"global": {}, "proyectos": {"demo": {}}}
        self.assertEqual(["claude"], adaptadores.activos(configuracion, "demo"))
        self.assertEqual(["claude"], adaptadores.activos(configuracion, "global"))

    def test_el_proyecto_hereda_los_de_global_y_puede_cambiarlos(self) -> None:
        configuracion = {"global": {"agentes": ["claude", "agents-md"]},
                         "proyectos": {"heredado": {}, "propio": {"agentes": ["claude"]}}}
        self.assertEqual(["claude", "agents-md"], adaptadores.activos(configuracion, "heredado"))
        self.assertEqual(["claude"], adaptadores.activos(configuracion, "propio"))

    def test_los_agentes_apagados_se_retiran(self) -> None:
        configuracion = {"global": {}, "proyectos": {"demo": {}}}
        self.assertEqual(["agents-md"], adaptadores.inactivos(configuracion, "demo"))


class BibliotecaPorFamiliasTest(unittest.TestCase):
    """La biblioteca se ordena por familias; el proyecto recibe la regla plana."""

    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        self.biblioteca, self.proyecto = raiz / "library", raiz / "proyecto"
        escribir(self.biblioteca / "tech/backend/laravel.md", "laravel")
        escribir(self.biblioteca / "practices/branching/trunk-based.md", "trunk")
        escribir(self.biblioteca / "practices/release/tag.cases.json", "[]")
        escribir(self.biblioteca / "skills/creating-laravel-endpoints/SKILL.md", "skill")
        self.proyecto.mkdir()
        self.configuracion = {"global": {"destino": str(raiz / "home"), "rutas": []},
                              "proyectos": {"demo": {"mas": ["laravel"]}}, "contexto": config.Contexto(raiz)}

    def test_el_indice_da_la_ruta_plana_del_proyecto(self) -> None:
        self.assertEqual({"tech/laravel.md": self.biblioteca / "tech/backend/laravel.md",
                          "practices/branching/trunk-based.md":
                              self.biblioteca / "practices/branching/trunk-based.md",
                          "skills/creating-laravel-endpoints/SKILL.md":
                              self.biblioteca / "skills/creating-laravel-endpoints/SKILL.md"},
                         biblioteca.indice(self.configuracion["contexto"]))

    def test_aplicar_copia_la_regla_de_su_familia_al_proyecto(self) -> None:
        claude.sincronizar_biblioteca(self.configuracion, "demo", self.proyecto, "apply")

        self.assertEqual("laravel", (self.proyecto / ".claude/rules/tech/laravel.md").read_text(encoding="utf-8"))
        self.assertEqual([], claude.sincronizar_biblioteca(self.configuracion, "demo", self.proyecto, "status"))

    def test_el_fin_de_linea_no_cuenta_como_diferencia(self) -> None:
        (self.biblioteca / "tech/backend/laravel.md").write_bytes(b"uno\r\ndos\r\n")
        escribir(self.proyecto / ".claude/rules/tech/laravel.md")
        (self.proyecto / ".claude/rules/tech/laravel.md").write_bytes(b"uno\ndos\n")

        self.assertEqual([], claude.sincronizar_biblioteca(self.configuracion, "demo", self.proyecto, "status"))

    def test_la_huella_no_depende_del_fin_de_linea(self) -> None:
        crlf, lf = self.proyecto / "crlf.md", self.proyecto / "lf.md"
        crlf.write_bytes(b"uno\r\ndos\r\n")
        lf.write_bytes(b"uno\ndos\n")

        self.assertEqual(biblioteca.huella([crlf]), biblioteca.huella([lf]))

    def test_la_huella_ordena_sin_distinguir_mayusculas(self) -> None:
        skill, script = self.proyecto / "SKILL.md", self.proyecto / "scripts/leer.py"
        escribir(skill, "skill")
        escribir(script, "script")
        esperada = hashlib.sha256(b"script" + b"skill").hexdigest()

        self.assertEqual(esperada, biblioteca.huella([skill, script]))

    def test_el_json_se_escribe_con_lf(self) -> None:
        ruta = self.proyecto / "settings.json"

        config.escribir_json(ruta, {"biblioteca": {"tech/laravel.md": "x"}})

        self.assertNotIn(b"\r", ruta.read_bytes())

    def test_dos_reglas_con_el_mismo_nombre_son_un_error(self) -> None:
        escribir(self.biblioteca / "tech/frontend/laravel.md")

        with self.assertRaisesRegex(DevkitError, "tech/laravel.md.*Cambie el nombre"):
            biblioteca.indice(self.configuracion["contexto"])

    def test_guardar_lleva_el_cambio_a_su_familia(self) -> None:
        claude.sincronizar_biblioteca(self.configuracion, "demo", self.proyecto, "apply")
        biblioteca.escribir_bloqueo(self.configuracion, "demo")
        escribir(self.proyecto / ".claude/rules/tech/laravel.md", "editada")

        claude.sincronizar_biblioteca(self.configuracion, "demo", self.proyecto, "save")

        self.assertEqual("editada", (self.biblioteca / "tech/backend/laravel.md").read_text(encoding="utf-8"))

    def test_una_regla_nueva_queda_sin_familia_hasta_ubicarla(self) -> None:
        escribir(self.proyecto / ".claude/rules/tech/octane.md", "nueva")
        self.configuracion["proyectos"]["demo"]["mas"].append("octane")

        claude.sincronizar_biblioteca(self.configuracion, "demo", self.proyecto, "save")

        self.assertTrue((self.biblioteca / "tech/backend/laravel.md").exists())
        self.assertEqual("nueva", (self.biblioteca / "tech/octane.md").read_text(encoding="utf-8"))
        self.assertIn("biblioteca: tech/octane.md no tiene familia", biblioteca.revisar(como_cargada(self.configuracion)))

    def test_aplicar_no_deja_la_carpeta_vacia_de_una_skill_retirada(self) -> None:
        self.configuracion["proyectos"]["demo"]["mas"] = ["laravel", "creating-laravel-endpoints"]
        claude.sincronizar_biblioteca(self.configuracion, "demo", self.proyecto, "apply")
        self.configuracion["proyectos"]["demo"]["mas"] = ["laravel"]

        claude.sincronizar_biblioteca(self.configuracion, "demo", self.proyecto, "apply")

        self.assertFalse((self.proyecto / ".claude/skills/creating-laravel-endpoints").exists())

    def test_una_copia_antigua_del_proyecto_no_pisa_la_biblioteca(self) -> None:
        escribir(self.proyecto / ".claude/rules/tech/laravel.md", "copia antigua")

        mensajes = claude.sincronizar_biblioteca(self.configuracion, "demo", self.proyecto, "save")

        self.assertEqual("laravel", (self.biblioteca / "tech/backend/laravel.md").read_text(encoding="utf-8"))
        self.assertTrue(any("rules/tech/laravel.md" in m and "no se guarda" in m for m in mensajes))


class PunteroLocalTest(unittest.TestCase):
    """El puntero nombra el comando `devkit`; la ruta del central la sabe la máquina."""

    def setUp(self) -> None:
        self.proyecto, self.central = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp()) / "central"

    def test_el_puntero_dice_donde_se_guarda_la_configuracion(self) -> None:
        claude.escribir_puntero_local(self.proyecto, "demo", self.central)

        texto = (self.proyecto / "CLAUDE.local.md").read_text(encoding="utf-8")
        self.assertIn("devkit save demo --si", texto)
        self.assertIn("devkit plan demo", texto)
        self.assertIn("devkit apply demo --si", texto)

    def test_nombra_el_repositorio_de_la_organizacion_que_lo_guarda(self) -> None:
        organizacion = Path(tempfile.mkdtemp()) / "acme-devkit-config"

        claude.escribir_puntero_local(self.proyecto, "demo", organizacion)

        texto = (self.proyecto / "CLAUDE.local.md").read_text(encoding="utf-8")
        self.assertIn(f"se guardan en `{organizacion.as_posix()}`", texto)
        self.assertIn("\ndevkit save demo --si", texto)

    def test_en_wsl_lee_por_mnt_y_corre_el_python_de_windows(self) -> None:
        organizacion = Path("C:/dev/acme-devkit-config")

        with mock.patch.object(claude, "es_de_wsl", return_value=True):
            claude.escribir_puntero_local(self.proyecto, "demo", organizacion)

        texto = (self.proyecto / "CLAUDE.local.md").read_text(encoding="utf-8")
        self.assertIn("se guardan en `/mnt/c/dev/acme-devkit-config`", texto)
        self.assertIn("devkit.exe save demo --si", texto)
        self.assertNotIn("\ndevkit save", texto)

    def test_conserva_las_notas_de_la_persona_y_no_se_repite(self) -> None:
        escribir(self.proyecto / "CLAUDE.local.md", "Mis notas.\n")

        self.assertTrue(claude.escribir_puntero_local(self.proyecto, "demo", self.central))
        self.assertFalse(claude.escribir_puntero_local(self.proyecto, "demo", self.central))

        texto = (self.proyecto / "CLAUDE.local.md").read_text(encoding="utf-8")
        self.assertIn("Mis notas.", texto)
        self.assertEqual(1, texto.count(claude.INICIO_DEL_PUNTERO))


class QuitarBaseTest(unittest.TestCase):
    def test_el_proyecto_privado_no_conserva_carpetas_vacias_de_la_base(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        global_, proyecto = raiz / "global", raiz / "proyecto"
        for relativa in ("rules/core/00.md", "skills/probar/SKILL.md", "skills/probar/scripts/revisar.py"):
            escribir(global_ / relativa)
            escribir(proyecto / ".claude" / relativa)
        escribir(proyecto / ".claude/skills/probar/scripts/__pycache__/revisar.pyc")
        escribir(proyecto / ".claude/rules/project/domain.md")
        configuracion = {"global": {"destino": str(raiz / "home"), "rutas": ["rules/core", "skills/probar"]},
                         "contexto": config.Contexto(raiz)}

        claude.quitar_base(configuracion, proyecto)

        self.assertFalse((proyecto / ".claude/rules/core").exists())
        self.assertFalse((proyecto / ".claude/skills").exists())
        self.assertTrue((proyecto / ".claude/rules/project/domain.md").exists())


class PasoAPrivadoTest(unittest.TestCase):
    def test_tras_pasar_a_privado_no_quedan_diferencias(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        central, proyecto = raiz / "central", raiz / "proyecto"
        config.escribir_json(central / "agents/claude/settings.json", {"enabledPlugins": {"diseno@mercado": True}})
        escribir(central / "projects/demo/CLAUDE.md")
        proyecto.mkdir()
        configuracion = {"global": {"destino": str(raiz / "home"), "rutas": []},
                         "proyectos": {"demo": {"destino": str(proyecto), "modo": "compartido"}},
                         "contexto": config.Contexto(central)}
        claude.ejecutar("apply", "demo", configuracion)
        configuracion["proyectos"]["demo"]["modo"] = "privado"
        claude.ejecutar("apply", "demo", configuracion)
        quedan = claude.ejecutar("status", "demo", configuracion)

        self.assertFalse(quedan)


class ValidarContraLaBaseTest(unittest.TestCase):
    """El validador del motor compara el proyecto con la base de su organización."""

    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp()).resolve()
        self.home, self.proyecto = self.raiz / "home", self.raiz / "proyecto"
        self.configuracion = {"global": {"destino": str(self.home), "rutas": ["rules/core", "rules/tech"]},
                              "proyectos": {"demo": {"destino": str(self.proyecto), "modo": "privado"}},
                              "contexto": config.Contexto(self.raiz / "central")}

    def validar(self) -> tuple[bool, str]:
        salida = io.StringIO()
        with redirect_stdout(salida):
            fallo = claude.validar(self.configuracion, "demo")
        return fallo, salida.getvalue()

    def test_una_referencia_a_la_base_de_la_organizacion_no_es_error(self) -> None:
        escribir(self.raiz / "central/global/rules/tech/testing.md", "# Pruebas\n")
        escribir(self.proyecto / ".claude/rules/tech/python-testing.md",
                 '---\npaths:\n  - "**/*.py"\n---\n\n# Pruebas\n\nAmplía `tech/testing.md`.\n')
        escribir(self.proyecto / "app.py", "")

        fallo, salida = self.validar()

        self.assertFalse(fallo, salida)
        self.assertIn("0 errores", salida)

    def test_la_copia_de_un_compartido_se_compara_con_su_organizacion(self) -> None:
        escribir(self.raiz / "central/global/rules/core/00.md", "# Conducta\n")
        escribir(self.home / "rules/core/00.md", "# Conducta de otra organización\n")
        self.configuracion["proyectos"]["demo"]["modo"] = "compartido"
        with redirect_stdout(io.StringIO()):
            claude.ejecutar("apply", "demo", self.configuracion)

        fallo, salida = self.validar()

        self.assertFalse(fallo, salida)
        self.assertIn("0 errores, 0 avisos", salida)

    def test_mide_el_costo_de_sus_muestras(self) -> None:
        escribir(self.raiz / "central/global/rules/core/00.md", "# Conducta\n")
        self.configuracion["proyectos"]["demo"]["muestras"] = ["app/x.py"]
        self.proyecto.mkdir()

        salida = self.validar()[1]

        self.assertIn("costo al tocar app/x.py: 1 archivo,", salida)


class SinSkillDeValidacionTest(unittest.TestCase):
    """`test` usa el probador de `configuring-ai-setup` de la base."""

    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        (raiz / "central/global").mkdir(parents=True)
        (raiz / "proyecto").mkdir()
        (raiz / "home").mkdir()
        self.configuracion = {"global": {"destino": str(raiz / "home"), "rutas": []},
                              "proyectos": {"demo": {"destino": str(raiz / "proyecto"), "modo": "privado"}},
                              "contexto": config.Contexto(raiz / "central")}

    def test_validar_no_necesita_la_skill(self) -> None:
        salida = io.StringIO()
        with redirect_stdout(salida):
            fallo = claude.validar(self.configuracion, "demo")

        self.assertFalse(fallo, salida.getvalue())
        self.assertNotIn("configuring-ai-setup", salida.getvalue())

    def test_probar_sin_probador_lo_explica_sin_nombrar_un_pack(self) -> None:
        with self.assertRaises(DevkitError) as error:
            claude.probar(self.configuracion, "demo", [])

        self.assertIn("ningún pack de su organización trae el probador", str(error.exception))
        self.assertNotIn("abitech", str(error.exception))


class ProbadorDeLaBaseTest(unittest.TestCase):
    """`test` corre el probador que trae la base de la organización, no el de ~/.claude."""

    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp()).resolve()
        self.scripts = self.raiz / "pack/global/skills/configuring-ai-setup/scripts"
        self.llamada = self.raiz / "llamada.txt"
        escribir(self.scripts / "check_rule_behavior.py",
                 "import sys, pathlib\n"
                 f"pathlib.Path({str(self.llamada)!r}).write_text(' '.join(sys.argv[1:]), encoding='utf-8')\n")
        (self.raiz / "proyecto").mkdir()
        self.configuracion = {"global": {"destino": str(self.raiz / "home"), "rutas": []},
                              "proyectos": {"demo": {"destino": str(self.raiz / "proyecto"), "modo": "privado"}},
                              "contexto": config.Contexto(self.raiz / "central", (), (self.raiz / "pack",))}

    def test_sin_casos_lo_explica(self) -> None:
        with mock.patch.object(claude.shutil, "which", return_value="claude"), \
                self.assertRaises(DevkitError) as error:
            claude.probar(self.configuracion, "demo", [])

        self.assertIn("ningún caso de comportamiento", str(error.exception))

    def test_sin_claude_en_el_path_lo_explica(self) -> None:
        escribir(self.scripts / "rule-cases.json", "[]")

        with mock.patch.object(claude.shutil, "which", return_value=None), self.assertRaises(DevkitError) as error:
            claude.probar(self.configuracion, "demo", [])

        self.assertIn("`claude`", str(error.exception))

    def test_si_el_probador_no_pudo_correr_sale_con_error(self) -> None:
        escribir(self.scripts / "rule-cases.json", "[]")
        escribir(self.scripts / "check_rule_behavior.py", "raise SystemExit(2)\n")

        with mock.patch.object(claude.shutil, "which", return_value="claude"), \
                self.assertRaises(DevkitError) as error:
            claude.probar(self.configuracion, "demo", [])

        self.assertIn("no pudo correr los casos", str(error.exception))

    def test_corre_el_probador_de_la_capa_con_las_opciones(self) -> None:
        escribir(self.scripts / "rule-cases.json", "[]")

        with mock.patch.object(claude.shutil, "which", return_value="claude"):
            fallo = claude.probar(self.configuracion, "demo", ["--modelo", "haiku"])

        self.assertFalse(fallo)
        self.assertIn("--modelo haiku", self.llamada.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
