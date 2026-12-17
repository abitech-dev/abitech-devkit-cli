import io
import os
import re
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from abitech_devkit import __version__, cli, config, maquina


class InitTest(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(tempfile.mkdtemp())
        self.repositorio = self.base / "acme-devkit-config"
        entorno = mock.patch.dict(os.environ, {
            maquina.VARIABLE_DEL_CENTRAL: "", "XDG_CONFIG_HOME": str(self.base / "config"),
        })
        entorno.start()
        self.addCleanup(entorno.stop)

    def devkit(self, *argumentos: str) -> tuple[int, str]:
        salida = io.StringIO()
        with redirect_stdout(salida), redirect_stderr(salida):
            codigo = cli.main(list(argumentos))
        return codigo, salida.getvalue()

    def test_el_repositorio_creado_pasa_check(self) -> None:
        self.devkit("init", str(self.repositorio))

        codigo, salida = self.devkit("--central", str(self.repositorio), "check")

        self.assertEqual(0, codigo, salida)

    def test_requirements_fija_la_version_del_motor_y_del_pack(self) -> None:
        self.devkit("init", str(self.repositorio))

        requisitos = (self.repositorio / "requirements.txt").read_text(encoding="utf-8")

        self.assertIn(f"abitechdev-devkit=={__version__}\n", requisitos)
        self.assertIn(f"abitechdev-devkit-pack=={__version__}\n", requisitos)

    def test_la_plantilla_lleva_el_nombre_de_la_carpeta(self) -> None:
        self.devkit("init", str(self.repositorio))

        archivos = [p for p in self.repositorio.rglob("*") if p.is_file() and ".git" not in p.parts]
        sin_completar = [p for p in archivos if re.search(r"__[A-Z]+__", p.read_text(encoding="utf-8"))]

        self.assertEqual([], sin_completar)
        self.assertIn("acme-devkit-config", (self.repositorio / "README.md").read_text(encoding="utf-8"))
        self.assertTrue((self.repositorio / ".github" / "workflows" / "ci.yml").is_file())
        self.assertTrue((self.repositorio / "projects" / "_plantilla" / "CLAUDE.md").is_file())

    def test_adding_projects_se_queda_fuera_de_los_proyectos(self) -> None:
        self.devkit("init", str(self.repositorio))

        base = config.leer_toml(self.repositorio / "devkit.toml")["global"]

        self.assertIn("skills/adding-projects", base["rutas"])
        self.assertIn("skills/adding-projects", base["rutas_personales"])

    def test_anota_el_repositorio_como_principal_de_la_maquina(self) -> None:
        codigo, _ = self.devkit("init", str(self.repositorio))

        self.assertEqual(0, codigo)
        self.assertEqual(self.repositorio.resolve(), maquina.expandir(maquina.leer()["central"]))

    def test_en_una_maquina_con_principal_lo_suma_como_organizacion(self) -> None:
        principal = self.base / "principal"
        principal.mkdir()
        config.escribir_toml(principal / "devkit.toml", {
            "global": {"destino": str(self.base / "home"), "rutas": []},
        }, "")
        self.devkit("join", str(principal))

        self.devkit("init", str(self.repositorio))

        organizaciones = maquina.leer()["organizaciones"]
        self.assertEqual(self.repositorio.resolve(), maquina.expandir(organizaciones["acme"]))

    @unittest.skipUnless(shutil.which("git"), "sin git")
    def test_inicia_git_en_main(self) -> None:
        self.devkit("init", str(self.repositorio))

        cabeza = (self.repositorio / ".git" / "HEAD").read_text(encoding="utf-8")

        self.assertEqual("ref: refs/heads/main\n", cabeza)

    def test_no_escribe_en_una_carpeta_con_archivos(self) -> None:
        self.repositorio.mkdir()
        (self.repositorio / "notas.txt").write_text("mío", encoding="utf-8")

        codigo, salida = self.devkit("init", str(self.repositorio))

        self.assertEqual(2, codigo)
        self.assertIn("no está vacía", salida)
        self.assertEqual(["notas.txt"], [p.name for p in self.repositorio.iterdir()])
