import io
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from abitech_devkit import adaptadores, config, fs, plan
from abitech_devkit.adaptadores import agents_md


def escribir(ruta: Path, texto: str = "x") -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


def fotografia(*carpetas: Path) -> dict[Path, bytes]:
    return {a: a.read_bytes() for c in carpetas for a in c.rglob("*") if a.is_file()}


class DiscoSimuladoTest(unittest.TestCase):
    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        escribir(self.raiz / "a.txt", "real")

    def test_lee_lo_que_escribio_sin_tocar_el_disco(self) -> None:
        with fs.simulado() as disco:
            fs.disco().escribir(self.raiz / "a.txt", b"nuevo")
            fs.disco().escribir(self.raiz / "sub/b.txt", b"b")
            leido = fs.disco().leer(self.raiz / "a.txt")
            listado = fs.archivos(self.raiz, ["sub"])

        self.assertEqual((b"nuevo", {"sub/b.txt"}), (leido, listado))
        self.assertEqual("real", (self.raiz / "a.txt").read_text(encoding="utf-8"))
        self.assertFalse((self.raiz / "sub").exists())
        self.assertEqual([("cambiar", self.raiz / "a.txt"), ("crear", self.raiz / "sub/b.txt")], disco.cambios())

    def test_lo_borrado_deja_de_existir_solo_en_la_simulacion(self) -> None:
        with fs.simulado() as disco:
            fs.disco().borrar(self.raiz / "a.txt")
            existe = fs.disco().existe(self.raiz / "a.txt")

        self.assertEqual((False, [("borrar", self.raiz / "a.txt")]), (existe, disco.cambios()))
        self.assertTrue((self.raiz / "a.txt").exists())

    def test_escribir_lo_mismo_o_cambiar_solo_el_fin_de_linea_no_es_cambio(self) -> None:
        (self.raiz / "crlf.txt").write_bytes(b"uno\r\ndos\r\n")
        with fs.simulado() as disco:
            fs.disco().escribir(self.raiz / "a.txt", b"real")
            fs.disco().escribir(self.raiz / "crlf.txt", b"uno\ndos\n")
            fs.disco().escribir(self.raiz / "temporal.txt", b"t")
            fs.disco().borrar(self.raiz / "temporal.txt")

        self.assertEqual([], disco.cambios())


class DiscoTest(unittest.TestCase):
    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        self.ajustes = self.raiz / "settings.json"
        escribir(self.ajustes, "previo")

    def test_si_el_disco_falla_al_escribir_queda_el_archivo_anterior(self) -> None:
        with mock.patch("os.fsync", side_effect=OSError("disco lleno")), self.assertRaises(OSError):
            fs.disco().escribir(self.ajustes, b"nuevo")

        self.assertEqual("previo", self.ajustes.read_text(encoding="utf-8"))
        self.assertEqual([self.ajustes], list(self.raiz.iterdir()))

    def test_si_el_disco_falla_al_copiar_queda_el_archivo_anterior(self) -> None:
        origen = self.raiz / "origen" / "settings.json"
        escribir(origen, "nuevo")

        with mock.patch("os.fsync", side_effect=OSError("disco lleno")), self.assertRaises(OSError):
            fs.disco().copiar(origen, self.ajustes)

        self.assertEqual("previo", self.ajustes.read_text(encoding="utf-8"))
        self.assertEqual({self.ajustes, origen.parent}, set(self.raiz.iterdir()))

    def test_escribir_y_copiar_no_dejan_temporales(self) -> None:
        origen = self.raiz / "origen.txt"
        escribir(origen, "copia")

        fs.disco().escribir(self.ajustes, b"nuevo")
        fs.disco().copiar(origen, self.raiz / "sub" / "copia.txt")

        self.assertEqual("nuevo", self.ajustes.read_text(encoding="utf-8"))
        self.assertEqual("copia", (self.raiz / "sub" / "copia.txt").read_text(encoding="utf-8"))
        self.assertEqual({self.ajustes, origen, self.raiz / "sub"}, set(self.raiz.iterdir()))
        self.assertEqual([self.raiz / "sub" / "copia.txt"], list((self.raiz / "sub").iterdir()))

    @unittest.skipIf(os.name == "nt", "Windows no tiene bits de permiso")
    def test_reescribir_conserva_los_permisos_del_archivo(self) -> None:
        self.ajustes.chmod(0o755)

        fs.disco().escribir(self.ajustes, b"nuevo")

        self.assertEqual(0o755, self.ajustes.stat().st_mode & 0o777)


class Central(unittest.TestCase):
    """Un central, un proyecto con git y un home en carpetas temporales."""

    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp()).resolve()
        self.central, self.proyecto, self.home = self.raiz / "central", self.raiz / "proyecto", self.raiz / "home"
        escribir(self.central / "global/rules/core/00.md", "# Conducta\n")
        escribir(self.central / "global/hooks/check_comments.py", "print()\n")
        config.escribir_json(self.central / "agents/claude/settings.json", {
            "enabledPlugins": {"diseno@mercado": True},
            "hooks": {"PostToolUse": [{"hooks": [{"type": "command", "command": "python",
                                                  "args": ["{CLAUDE_HOME}/hooks/check_comments.py"]}]}]}})
        escribir(self.central / "global/hooks/check_commit_message.py", "print()\n")
        escribir(self.central / "library/tech/backend/laravel.md", '---\npaths:\n  - "**/*.php"\n---\n\n# L\n')
        escribir(self.central / "projects/demo/CLAUDE.md", "# Demo\n")
        config.escribir_json(self.central / "projects/demo/.claude/settings.json", {"permissions": {}})
        self.proyecto.mkdir()
        (self.home / ".claude").mkdir(parents=True)
        subprocess.run(["git", "init", "-q"], cwd=self.proyecto, check=True)
        for parche in (mock.patch.object(agents_md, "home_codex", lambda: self.home / ".codex"),
                       mock.patch.object(agents_md, "home_agentes", lambda: self.home / ".agents")):
            parche.start()
        self.addCleanup(mock.patch.stopall)

    def configuracion(self, **proyecto) -> dict:
        return {"global": {"destino": str(self.home / ".claude"), "rutas": ["rules/core", "hooks"],
                           "verificador_de_commits": "hooks/check_commit_message.py"},
                "projects": {"demo": {"destino": str(self.proyecto), "modo": "compartido", "mas": ["laravel"],
                                      **proyecto}},
                "contexto": config.Contexto(self.central)}

    def calcular(self, configuracion: dict, etiqueta: str = "demo") -> list[plan.Cambio]:
        with redirect_stdout(io.StringIO()):
            return plan.calcular(configuracion, etiqueta)

    def restaurar(self, configuracion: dict, etiqueta: str = "demo") -> None:
        with redirect_stdout(io.StringIO()):
            plan.restaurar(configuracion, etiqueta)


class PlanTest(Central):
    def test_calcular_no_escribe_en_el_proyecto_ni_en_el_central(self) -> None:
        antes = fotografia(self.proyecto, self.central)

        self.calcular(self.configuracion())

        self.assertEqual(antes, fotografia(self.proyecto, self.central))

    def test_el_plan_anuncia_lo_que_restaurar_cambia(self) -> None:
        for modo in ("compartido", "privado"):
            with self.subTest(modo=modo):
                configuracion = self.configuracion(modo=modo, agentes=["claude", "agents-md"])
                previsto = {cambio.ruta for cambio in self.calcular(configuracion)}
                antes = fotografia(self.proyecto, self.central)
                self.restaurar(configuracion)
                despues = fotografia(self.proyecto, self.central)

                cambiados = {r for r in antes.keys() | despues.keys() if antes.get(r) != despues.get(r)}
                self.assertEqual(cambiados, previsto)

    def test_el_plan_del_compartido_lleva_los_hooks_de_la_base(self) -> None:
        cambios = {cambio.ruta: cambio.operacion for cambio in self.calcular(self.configuracion())}

        self.assertEqual("crear", cambios[self.proyecto / ".claude/settings.json"])
        self.assertEqual("crear", cambios[self.proyecto / ".claude/hooks/check_comments.py"])
        self.assertEqual("cambiar", cambios[self.central / "projects/demo/.claude/settings.json"])

    def test_instala_el_verificador_de_commits_que_declara_la_base(self) -> None:
        rutas = {cambio.ruta for cambio in self.calcular(self.configuracion())}

        self.assertIn(self.proyecto / ".git/hooks/commit-msg", rutas)

    def test_sin_verificador_declarado_no_instala_el_hook(self) -> None:
        configuracion = self.configuracion()
        del configuracion["global"]["verificador_de_commits"]

        rutas = {cambio.ruta for cambio in self.calcular(configuracion)}

        self.assertNotIn(self.proyecto / ".git/hooks/commit-msg", rutas)

    def test_sin_el_archivo_del_verificador_no_instala_el_hook(self) -> None:
        (self.central / "global/hooks/check_commit_message.py").unlink()

        rutas = {cambio.ruta for cambio in self.calcular(self.configuracion())}

        self.assertNotIn(self.proyecto / ".git/hooks/commit-msg", rutas)

    def test_al_pasar_a_compartido_vuelve_a_git_lo_que_se_versiona(self) -> None:
        self.restaurar(self.configuracion(modo="privado", agentes=["claude", "agents-md"]))

        self.restaurar(self.configuracion(modo="compartido", agentes=["claude", "agents-md"]))

        exclusion = (self.proyecto / ".git/info/exclude").read_text(encoding="utf-8").splitlines()
        self.assertIn("/CLAUDE.local.md", exclusion)
        for versionada in ("/CLAUDE.md", "/.claude/", "/AGENTS.md", "/.agents/"):
            self.assertNotIn(versionada, exclusion)

    def test_el_compartido_deja_fuera_de_git_los_ajustes_de_la_maquina(self) -> None:
        self.restaurar(self.configuracion(modo="compartido"))

        exclusion = (self.proyecto / ".git/info/exclude").read_text(encoding="utf-8").splitlines()
        self.assertTrue((self.proyecto / ".claude/settings.local.json").is_file())
        self.assertIn("/.claude/settings.local.json", exclusion)

    def test_tras_restaurar_el_plan_queda_vacio(self) -> None:
        for modo in ("compartido", "privado"):
            with self.subTest(modo=modo):
                configuracion = self.configuracion(modo=modo, agentes=["claude", "agents-md"])
                self.restaurar(configuracion)

                self.assertEqual([], self.calcular(configuracion))

    def test_el_plan_del_global_tras_restaurar_queda_vacio(self) -> None:
        configuracion = self.configuracion()
        self.assertTrue(self.calcular(configuracion, "global"))

        self.restaurar(configuracion, "global")

        self.assertEqual([], self.calcular(configuracion, "global"))


class RespaldoTest(unittest.TestCase):
    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp()).resolve()
        self.destino, self.carpeta = self.raiz / "destino", self.raiz / "respaldo"

    def test_copia_lo_que_se_borra_o_cambia_con_su_ruta_en_el_destino(self) -> None:
        for nombre in ("borrada.md", "cambiada.md"):
            escribir(self.destino / "rules" / nombre, nombre)
        cambios = [plan.Cambio("borrar", self.destino / "rules/borrada.md"),
                   plan.Cambio("cambiar", self.destino / "rules/cambiada.md"),
                   plan.Cambio("crear", self.destino / "rules/nueva.md")]

        total = plan.respaldar(cambios, self.destino, self.carpeta)

        self.assertEqual(2, total)
        self.assertEqual({self.carpeta / "rules/borrada.md": b"borrada.md",
                          self.carpeta / "rules/cambiada.md": b"cambiada.md"}, fotografia(self.carpeta))

    def test_lo_de_fuera_del_destino_va_aparte_con_su_ruta_completa(self) -> None:
        ajena = self.raiz / "central" / "settings.json"
        escribir(ajena, "{}")

        plan.respaldar([plan.Cambio("cambiar", ajena)], self.destino, self.carpeta)

        copia = self.carpeta / plan.FUERA_DEL_DESTINO / Path(*ajena.parts[1:])
        self.assertEqual({copia: b"{}"}, fotografia(self.carpeta))


class CapacidadesTest(unittest.TestCase):
    def test_cada_adaptador_declara_su_contrato(self) -> None:
        for nombre in adaptadores.instalados():
            with self.subTest(adaptador=nombre):
                modulo = adaptadores.modulo(nombre)

                self.assertEqual(nombre, modulo.NOMBRE)
                self.assertEqual(adaptadores.API_VERSION, modulo.API_VERSION)
                self.assertTrue(set(modulo.CAPACIDADES) <= adaptadores.CAPACIDADES)

    def test_avisa_lo_que_un_agente_no_admite(self) -> None:
        configuracion = {"global": {"rutas": ["rules/core", "hooks", "agents", "skills/x"], "agentes": ["agents-md"]},
                         "projects": {}}

        avisos = adaptadores.avisos(configuracion, "global")

        self.assertEqual(["agents-md no carga reglas por ruta; las recibe como índice",
                          "agents-md no admite hooks; no recibe: hooks",
                          "agents-md no admite subagentes; no recibe: agents"], avisos)

    def test_claude_lo_admite_todo(self) -> None:
        configuracion = {"global": {"rutas": ["rules/core", "hooks", "agents"]}, "projects": {}}

        self.assertEqual([], adaptadores.avisos(configuracion, "global"))


if __name__ == "__main__":
    unittest.main()
