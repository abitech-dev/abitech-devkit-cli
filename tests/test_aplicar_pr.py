import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any
from unittest import mock

from test_propuesta import git, ramas_remotas

from abitech_devkit import cli, config, propuesta
from abitech_devkit.errores import DevkitError
from abitech_devkit.fs import escribir_texto

REGLA = ".claude/rules/tech/laravel.md"


def proyecto_con_origen() -> tuple[Path, Path]:
    """Un proyecto compartido clonado de su origen, en una rama de trabajo."""
    origen = Path(tempfile.mkdtemp()) / "origen.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origen)], check=True)
    proyecto = Path(tempfile.mkdtemp()) / "mi-app"
    proyecto.mkdir()
    git(proyecto, "init", "-q", "-b", "main")
    git(proyecto, "config", "user.email", "prueba@example.com")
    git(proyecto, "config", "user.name", "Prueba")
    escribir_texto(proyecto / REGLA, "vieja\n")
    git(proyecto, "add", "-A")
    git(proyecto, "commit", "-q", "-m", "inicio")
    git(proyecto, "remote", "add", "origin", str(origen))
    git(proyecto, "push", "-q", "-u", "origin", "main")
    git(proyecto, "remote", "set-head", "origin", "main")
    git(proyecto, "switch", "-q", "-c", "trabajo")
    escribir_texto(proyecto / "en-curso.txt", "sin commit\n")
    return proyecto, origen


def configuracion(proyecto: Path, modo: str = "compartido") -> dict[str, Any]:
    return {"proyectos": {"demo": {"modo": modo, "destino": str(proyecto)}}}


def aplicar_con(texto: str):
    def aplicar(conf: dict[str, Any]) -> None:
        escribir_texto(Path(conf["proyectos"]["demo"]["destino"]) / REGLA, texto)
    return aplicar


class ProponerAplicacionTest(unittest.TestCase):
    def setUp(self) -> None:
        sin_gh = mock.patch.object(propuesta.shutil, "which", return_value=None)
        sin_gh.start()
        self.addCleanup(sin_gh.stop)
        self.proyecto, self.origen = proyecto_con_origen()

    def proponer(self, aplicar, modo: str = "compartido") -> str:
        salida = io.StringIO()
        with redirect_stdout(salida):
            propuesta.proponer_aplicacion(configuracion(self.proyecto, modo), "demo", aplicar)
        return salida.getvalue()

    def test_sube_lo_aplicado_en_una_rama_sacada_de_main(self) -> None:
        salida = self.proponer(aplicar_con("nueva\n"))

        [rama] = ramas_remotas(self.origen)
        self.assertTrue(rama.startswith("devkit/aplicar-"))
        self.assertEqual("nueva", git(self.origen, "show", f"{rama}:{REGLA}"))
        self.assertEqual(git(self.origen, "rev-parse", "main"), git(self.origen, "rev-parse", f"{rama}~1"))
        mensaje = subprocess.run(["git", "log", "-1", "--format=%s", rama], cwd=self.origen, capture_output=True,
                                 text=True, encoding="utf-8", check=True).stdout.strip()
        self.assertEqual("chore(devkit): aplicar la configuración", mensaje)
        self.assertIn(rama, salida)

    def test_no_toca_la_rama_ni_los_archivos_del_proyecto(self) -> None:
        carpeta = propuesta.carpeta_temporal
        usadas: list[Path] = []
        with mock.patch.object(propuesta, "carpeta_temporal",
                               side_effect=lambda *a: usadas.append(carpeta(*a)) or usadas[-1]):
            self.proponer(aplicar_con("nueva\n"))
        [temporal] = usadas

        self.assertEqual("trabajo", git(self.proyecto, "rev-parse", "--abbrev-ref", "HEAD"))
        self.assertEqual("vieja\n", (self.proyecto / REGLA).read_text(encoding="utf-8"))
        self.assertTrue((self.proyecto / "en-curso.txt").exists())
        self.assertEqual(1, len(git(self.proyecto, "worktree", "list").splitlines()))
        self.assertFalse(temporal.parent.exists())
        self.assertEqual(["main", "trabajo"], git(self.proyecto, "branch", "--format=%(refname:short)").split())

    def test_aplica_en_la_copia_aunque_la_configuracion_reuna_organizaciones(self) -> None:
        reunida = configuracion(self.proyecto)
        reunida["por_organizacion"] = {"acme": configuracion(self.proyecto)}

        def aplicar(conf: dict[str, Any]) -> None:
            suya = config.organizacion_de(conf, "demo")
            escribir_texto(Path(suya["proyectos"]["demo"]["destino"]) / REGLA, "nueva\n")

        with redirect_stdout(io.StringIO()):
            propuesta.proponer_aplicacion(reunida, "demo", aplicar)

        self.assertEqual("vieja\n", (self.proyecto / REGLA).read_text(encoding="utf-8"))
        [rama] = ramas_remotas(self.origen)
        self.assertEqual("nueva", git(self.origen, "show", f"{rama}:{REGLA}"))

    def test_al_dia_con_main_no_sube_nada(self) -> None:
        salida = self.proponer(aplicar_con("vieja\n"))

        self.assertEqual([], ramas_remotas(self.origen))
        self.assertIn("demo: main ya tiene la configuración; no hay nada que proponer.", salida)

    def test_con_una_rama_pendiente_igual_no_sube_otra(self) -> None:
        self.proponer(aplicar_con("nueva\n"))
        [pendiente] = ramas_remotas(self.origen)

        salida = self.proponer(aplicar_con("nueva\n"))

        self.assertEqual([pendiente], ramas_remotas(self.origen))
        self.assertIn(f"demo: la rama {pendiente} ya propone lo mismo; fusione su PR.", salida)

    def test_dos_ramas_en_el_mismo_segundo_no_chocan(self) -> None:
        with mock.patch.object(propuesta, "datetime") as reloj:
            reloj.now.return_value.__format__ = lambda *_: "20261221-120000"
            self.proponer(aplicar_con("nueva\n"))
            self.proponer(aplicar_con("otra\n"))

        self.assertEqual(["devkit/aplicar-20261221-120000", "devkit/aplicar-20261221-120000-2"],
                         sorted(ramas_remotas(self.origen)))

    def test_con_una_rama_pendiente_distinta_sube_la_nueva(self) -> None:
        self.proponer(aplicar_con("nueva\n"))

        self.proponer(aplicar_con("otra\n"))

        self.assertEqual(2, len(ramas_remotas(self.origen)))

    def test_un_proyecto_privado_no_se_propone(self) -> None:
        with self.assertRaisesRegex(DevkitError, "privado"):
            self.proponer(aplicar_con("nueva\n"), modo="privado")

        self.assertEqual([], ramas_remotas(self.origen))

    def test_con_gh_abre_el_pr_de_la_rama(self) -> None:
        with mock.patch.object(propuesta.shutil, "which", return_value="gh"), \
             mock.patch.object(propuesta, "abrir_pr", return_value="https://example.com/pr/1") as abrir:
            salida = self.proponer(aplicar_con("nueva\n"))

        [rama] = ramas_remotas(self.origen)
        self.assertEqual(rama, abrir.call_args.args[1])
        self.assertIn("https://example.com/pr/1", salida)


class CuentaDeGithubTest(unittest.TestCase):
    def test_el_alias_ssh_va_antes_que_el_dueno(self) -> None:
        self.assertEqual(["acme-dev", "AcmeOrg"], propuesta.cuentas_candidatas("git@github-acme-dev:AcmeOrg/app.git"))

    def test_un_remoto_que_no_es_de_github_no_da_cuentas(self) -> None:
        self.assertEqual([], propuesta.cuentas_candidatas("git@gitlab.com:acme/app.git"))

    def test_abrir_pr_usa_el_token_de_la_cuenta_del_remoto(self) -> None:
        llamadas: list[tuple[list[str], dict[str, str] | None]] = []

        def correr(comando: list[str], **opciones: Any) -> subprocess.CompletedProcess[str]:
            llamadas.append((comando, opciones.get("env")))
            if comando[:3] == ["git", "remote", "get-url"] or comando[-3:] == ["remote", "get-url", "origin"]:
                return subprocess.CompletedProcess(comando, 0, "git@github-acme-dev:AcmeOrg/app.git\n", "")
            if comando[:4] == ["gh", "auth", "token", "-u"]:
                return subprocess.CompletedProcess(comando, 0 if comando[4] == "acme-dev" else 1, "gho_x\n", "")
            return subprocess.CompletedProcess(comando, 0, "https://example.com/pr/2\n", "")

        with mock.patch.object(propuesta.subprocess, "run", side_effect=correr), \
             mock.patch.object(propuesta, "git_en", side_effect=lambda _, *a, **o: correr(["git", *a])), \
             mock.patch.dict(propuesta.os.environ, {"GH_TOKEN": ""}):
            enlace = propuesta.abrir_pr(Path("."), "rama", "t", "c")

        creado = next(entorno for comando, entorno in llamadas if comando[:3] == ["gh", "pr", "create"])
        self.assertEqual("https://example.com/pr/2", enlace)
        self.assertEqual("gho_x", (creado or {}).get("GH_TOKEN"))


class AplicarConPrDesdeLaCliTest(unittest.TestCase):
    def test_apply_pr_propone_solo_los_compartidos(self) -> None:
        conf = {"proyectos": {"uno": {"modo": "compartido"}, "dos": {"modo": "privado"}},
                "global": {"destino": "~"}}
        salida = io.StringIO()
        with mock.patch.object(cli, "objetivos", return_value=["global", "uno", "dos"]), \
             mock.patch.object(cli.config, "organizacion_de", side_effect=lambda c, _: c), \
             mock.patch.object(cli.propuesta, "proponer_aplicacion", return_value=0) as proponer, \
             redirect_stdout(salida):
            codigo = cli.aplicar_con_pr("todo", conf)

        self.assertEqual(0, codigo)
        self.assertEqual(["uno"], [llamada.args[1] for llamada in proponer.call_args_list])
        self.assertIn("dos: privado; sus reglas no entran a git, así que no hay PR que abrir.", salida.getvalue())


if __name__ == "__main__":
    unittest.main()
