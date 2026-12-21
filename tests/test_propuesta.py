import io
import os
import subprocess
import tempfile
import tomllib
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from abitech_devkit import cli, config, maquina, propuesta
from abitech_devkit.errores import DevkitError
from abitech_devkit.fs import escribir_texto

REGLA = ".claude/rules/project/demo.md"


def git(carpeta: Path, *argumentos: str) -> str:
    salida = subprocess.run(["git", *argumentos], cwd=carpeta, capture_output=True, text=True, check=True)
    return salida.stdout.strip()


def central_con_origen() -> tuple[Path, Path]:
    """Una central clonada de su origen, en una rama de trabajo distinta de main."""
    origen = Path(tempfile.mkdtemp()) / "origen.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origen)], check=True)
    central = Path(tempfile.mkdtemp()) / "central"
    central.mkdir()
    git(central, "init", "-q", "-b", "main")
    git(central, "config", "user.email", "prueba@example.com")
    git(central, "config", "user.name", "Prueba")
    (central / "projects/demo/.claude/rules/project").mkdir(parents=True)
    (central / "projects/demo" / REGLA).write_text("original\n", encoding="utf-8")
    (central / "devkit.toml").write_text('[proyectos.demo]\nmodo = "privado"\n', encoding="utf-8")
    git(central, "add", "-A")
    git(central, "commit", "-q", "-m", "inicio")
    git(central, "remote", "add", "origin", str(origen))
    git(central, "push", "-q", "-u", "origin", "main")
    git(central, "remote", "set-head", "origin", "main")
    git(central, "switch", "-q", "-c", "trabajo")
    (central / "otro.md").write_text("en curso\n", encoding="utf-8")
    git(central, "add", "-A")
    git(central, "commit", "-q", "-m", "trabajo en curso")
    return central, origen


def configuracion(central: Path) -> dict:
    return {"proyectos": {"demo": {"modo": "privado"}}, "carpetas": {"demo": central / "projects/demo"},
            "contexto": config.Contexto(central.resolve())}


def guardar_con(texto: str, fuera: Path | None = None):
    def guardar(conf: dict) -> None:
        escribir_texto(conf["carpetas"]["demo"] / REGLA, texto)
        if fuera:
            escribir_texto(fuera, texto)
    return guardar


def ramas_remotas(origen: Path) -> list[str]:
    return [r for r in git(origen, "branch", "--format=%(refname:short)").splitlines() if r != "main"]


class ProponerTest(unittest.TestCase):
    def setUp(self) -> None:
        sin_gh = mock.patch.object(propuesta.shutil, "which", return_value=None)
        sin_gh.start()
        self.addCleanup(sin_gh.stop)
        self.central, self.origen = central_con_origen()

    def proponer(self, guardar) -> str:
        salida = io.StringIO()
        with redirect_stdout(salida):
            propuesta.proponer(configuracion(self.central), "demo", guardar)
        return salida.getvalue()

    def test_sube_lo_editado_en_una_rama_sacada_de_main(self) -> None:
        salida = self.proponer(guardar_con("editado\n"))

        [rama] = ramas_remotas(self.origen)
        self.assertEqual("editado", git(self.origen, "show", f"{rama}:projects/demo/{REGLA}"))
        self.assertEqual(git(self.origen, "rev-parse", "main"), git(self.origen, "rev-parse", f"{rama}~1"))
        self.assertIn(rama, salida)

    def test_no_toca_la_rama_ni_los_archivos_de_la_central(self) -> None:
        self.proponer(guardar_con("editado\n"))

        self.assertEqual("trabajo", git(self.central, "rev-parse", "--abbrev-ref", "HEAD"))
        self.assertEqual("", git(self.central, "status", "--short"))
        self.assertEqual("original\n", (self.central / "projects/demo" / REGLA).read_text(encoding="utf-8"))
        self.assertEqual(1, len(git(self.central, "worktree", "list").splitlines()))

    def test_sin_cambios_respecto_de_main_no_sube_nada(self) -> None:
        salida = self.proponer(guardar_con("original\n"))

        self.assertEqual([], ramas_remotas(self.origen))
        self.assertIn("ya está guardado", salida)

    def test_lo_que_caeria_fuera_de_la_central_detiene_sin_subir(self) -> None:
        fuera = Path(tempfile.mkdtemp()) / "biblioteca/regla.md"

        with self.assertRaises(DevkitError) as error:
            self.proponer(guardar_con("editado\n", fuera))

        self.assertIn("fuera de", str(error.exception))
        self.assertFalse(fuera.exists())
        self.assertEqual([], ramas_remotas(self.origen))
        self.assertEqual(1, len(git(self.central, "worktree", "list").splitlines()))

    def test_sin_origin_head_pregunta_la_rama_principal_al_remoto(self) -> None:
        git(self.central, "remote", "set-head", "origin", "--delete")

        self.proponer(guardar_con("editado\n"))

        [rama] = ramas_remotas(self.origen)
        self.assertEqual(git(self.origen, "rev-parse", "main"), git(self.origen, "rev-parse", f"{rama}~1"))

    def test_si_el_head_del_remoto_no_existe_usa_origin_main(self) -> None:
        # `git init --bare` sin -b deja HEAD en una rama que nadie subió.
        git(self.origen, "symbolic-ref", "HEAD", "refs/heads/master")
        git(self.central, "remote", "set-head", "origin", "--delete")

        self.proponer(guardar_con("editado\n"))

        [rama] = ramas_remotas(self.origen)
        self.assertEqual(git(self.origen, "rev-parse", "main"), git(self.origen, "rev-parse", f"{rama}~1"))

    def test_sin_remoto_origin_dice_como_agregarlo(self) -> None:
        git(self.central, "remote", "remove", "origin")

        with self.assertRaises(DevkitError) as error:
            self.proponer(guardar_con("editado\n"))

        self.assertIn("no tiene el remoto origin", str(error.exception))
        self.assertIn("remote add origin", str(error.exception))
        self.assertEqual("trabajo", git(self.central, "branch", "--show-current"))

    def test_sin_rama_principal_da_un_comando_que_la_fija(self) -> None:
        git(self.origen, "symbolic-ref", "HEAD", "refs/heads/master")
        git(self.central, "remote", "set-head", "origin", "--delete")
        git(self.origen, "branch", "-m", "main", "estable")
        git(self.central, "fetch", "-q", "--prune", "origin")
        git(self.central, "branch", "-q", "--unset-upstream", "main")

        with self.assertRaises(DevkitError) as error:
            self.proponer(guardar_con("editado\n"))

        self.assertIn("remote set-head origin estable`", str(error.exception))
        self.assertNotIn("--auto", str(error.exception))

    def test_si_gh_falla_lo_resume_en_su_propia_linea(self) -> None:
        sin_sesion = subprocess.CompletedProcess(["gh"], 4, "", "To get started with GitHub CLI, please run:  "
                                                 "gh auth login\nAlternatively, populate the GH_TOKEN variable.\n")
        real = subprocess.run

        def correr(comando, *argumentos, **opciones):
            return sin_sesion if comando[0] == "gh" else real(comando, *argumentos, **opciones)

        with mock.patch.object(propuesta.shutil, "which", return_value="gh"), \
             mock.patch.object(propuesta.subprocess, "run", side_effect=correr):
            lineas = self.proponer(guardar_con("editado\n")).splitlines()

        [rama] = ramas_remotas(self.origen)
        self.assertEqual(f"demo: 1 archivo en la rama {rama}.", lineas[0])
        self.assertIn("abra el PR en el remoto", lineas[1])
        self.assertNotIn("GH_TOKEN", "\n".join(lineas))

    def test_con_gh_abre_el_pr_de_la_rama(self) -> None:
        with mock.patch.object(propuesta.shutil, "which", return_value="gh"), \
             mock.patch.object(propuesta, "abrir_pr", return_value="https://example.com/pr/1") as abrir:
            salida = self.proponer(guardar_con("editado\n"))

        [rama] = ramas_remotas(self.origen)
        self.assertEqual(rama, abrir.call_args.args[1])
        self.assertIn("https://example.com/pr/1", salida)


class CentralConDemo(unittest.TestCase):
    """Un central con el proyecto demo aplicado y su rama main en el origen."""

    def setUp(self) -> None:
        self.central, self.origen = central_con_origen()
        self.destino, home = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
        git(self.destino, "init", "-q")
        (self.central / "library/tech/backend").mkdir(parents=True)
        (self.central / "library/tech/backend/laravel.md").write_text("laravel\n", encoding="utf-8")
        (self.central / "devkit.toml").write_text(
            f'[global]\ndestino = "{home.as_posix()}"\nrutas = []\n\n'
            '[proyectos.demo]\nmodo = "privado"\nmas = ["laravel"]\n', encoding="utf-8")
        for parche in (mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: "",
                                                    "XDG_CONFIG_HOME": str(home)}),
                       mock.patch.object(propuesta.shutil, "which", return_value=None)):
            parche.start()
            self.addCleanup(parche.stop)
        maquina.ruta().parent.mkdir(parents=True)
        maquina.anotar(maquina.ruta(), "destinos", "demo", self.destino.as_posix())
        self.devkit("apply", "demo", "--si")
        git(self.central, "switch", "-q", "main")
        git(self.central, "add", "-A")
        git(self.central, "commit", "-q", "-m", "biblioteca")
        git(self.central, "push", "-q", "origin", "main")

    def devkit(self, *argumentos: str) -> int:
        with redirect_stdout(io.StringIO()):
            return cli.main(["--central", str(self.central), *argumentos])



class PullPrDeLaBibliotecaTest(CentralConDemo):
    """`save --pr` de un proyecto del central guarda la biblioteca en la copia."""

    def test_propone_la_regla_editada_en_su_familia(self) -> None:
        (self.destino / ".claude/rules/tech/laravel.md").write_text("editada\n", encoding="utf-8")

        self.assertEqual(0, self.devkit("save", "demo", "--pr"))

        [rama] = ramas_remotas(self.origen)
        self.assertEqual("editada", git(self.origen, "show", f"{rama}:library/tech/backend/laravel.md"))
        self.assertEqual("laravel\n", (self.central / "library/tech/backend/laravel.md").read_text(encoding="utf-8"))

    def bloqueo(self, referencia: str) -> dict:
        return tomllib.loads(git(self.origen, "show", f"{referencia}:devkit.lock"))["proyectos"]["demo"]["biblioteca"]

    def test_tras_fusionar_el_pull_y_apply_dejan_limpia_la_central(self) -> None:
        (self.destino / ".claude/rules/tech/laravel.md").write_text("editada\n", encoding="utf-8")

        self.assertEqual(0, self.devkit("save", "demo", "--pr"))
        [rama] = ramas_remotas(self.origen)
        git(self.origen, "update-ref", "refs/heads/main", f"refs/heads/{rama}")
        git(self.central, "pull", "-q")
        self.assertEqual(0, self.devkit("apply", "demo", "--si"))

        self.assertEqual("", git(self.central, "status", "--short", "--untracked-files=all"))

    def test_no_da_por_adoptada_otra_pieza_que_el_proyecto_no_aplico(self) -> None:
        (self.central / "library/tech/backend/vue.md").write_text("vue\n", encoding="utf-8")
        toml = self.central / "devkit.toml"
        toml.write_text(toml.read_text(encoding="utf-8").replace('mas = ["laravel"]', 'mas = ["laravel", "vue"]'),
                        encoding="utf-8")
        self.devkit("apply", "demo", "--si")
        (self.central / "library/tech/backend/vue.md").write_text("vue nueva\n", encoding="utf-8")
        git(self.central, "add", "-A")
        git(self.central, "commit", "-q", "-m", "vue")
        git(self.central, "push", "-q", "origin", "main")
        adoptada = self.bloqueo("main")["tech/vue.md"]
        (self.destino / ".claude/rules/tech/laravel.md").write_text("editada\n", encoding="utf-8")

        self.assertEqual(0, self.devkit("save", "demo", "--pr"))

        [rama] = ramas_remotas(self.origen)
        self.assertEqual(adoptada, self.bloqueo(rama)["tech/vue.md"])
        self.assertNotEqual(self.bloqueo("main")["tech/laravel.md"], self.bloqueo(rama)["tech/laravel.md"])


class PullPrDeLaDeclaracionTest(CentralConDemo):
    """`save --pr` lleva la tabla del proyecto en `devkit.toml` y su huella."""

    def rama(self, archivo: str) -> str:
        [rama] = ramas_remotas(self.origen)
        return git(self.origen, "show", f"{rama}:{archivo}")

    def test_tras_add_lleva_la_tabla_y_la_huella_del_proyecto_nuevo(self) -> None:
        app = Path(tempfile.mkdtemp()) / "app"
        app.mkdir()
        git(app, "init", "-q")
        escribir_texto(self.central / "projects/_plantilla/CLAUDE.md", "# CLAUDE.md\n")
        self.assertEqual(0, self.devkit("add", str(app), "--mas", "laravel"))
        self.assertEqual(0, self.devkit("apply", "app", "--si"))

        self.assertEqual(0, self.devkit("save", "app", "--pr"))

        declaracion = tomllib.loads(self.rama("devkit.toml"))["proyectos"]
        self.assertEqual({"modo": "privado", "mas": ["laravel"]}, declaracion["app"])
        self.assertIn("demo", declaracion)
        self.assertIn("tech/laravel.md", tomllib.loads(self.rama("devkit.lock"))["proyectos"]["app"]["biblioteca"])

    def sumar_app(self) -> None:
        """Declara y aplica app como lo hace `add`, sin guardar nada en git."""
        app = Path(tempfile.mkdtemp()) / "app"
        app.mkdir()
        git(app, "init", "-q")
        self.devkit("add", str(app), "--mas", "laravel")
        self.devkit("apply", "app", "--si")

    def test_tras_add_deja_limpia_la_central_y_el_pull_pasa_tras_fusionar(self) -> None:
        escribir_texto(self.central / "projects/_plantilla/CLAUDE.md", "# CLAUDE.md\n")
        git(self.central, "add", "-A")
        git(self.central, "commit", "-q", "-m", "plantilla")
        git(self.central, "push", "-q", "origin", "main")
        self.sumar_app()

        self.assertEqual(0, self.devkit("save", "app", "--pr"))

        self.assertEqual("main", git(self.central, "rev-parse", "--abbrev-ref", "HEAD"))
        self.assertEqual("", git(self.central, "status", "--short", "--untracked-files=all"))
        [rama] = ramas_remotas(self.origen)
        git(self.origen, "update-ref", "refs/heads/main", f"refs/heads/{rama}")
        git(self.central, "pull", "-q")
        self.assertIn("app", tomllib.loads((self.central / "devkit.toml").read_text(encoding="utf-8"))["proyectos"])
        self.assertTrue((self.central / "projects/app/CLAUDE.md").exists())

    def test_tras_add_sin_plantilla_conserva_en_la_central_lo_ajeno(self) -> None:
        self.sumar_app()
        (self.central / "notas.md").write_text("pendiente\n", encoding="utf-8")

        self.assertEqual(0, self.devkit("save", "app", "--pr"))

        self.assertEqual("?? notas.md", git(self.central, "status", "--short", "--untracked-files=all"))
        [rama] = ramas_remotas(self.origen)
        self.assertIn("app", tomllib.loads(git(self.origen, "show", f"{rama}:devkit.toml"))["proyectos"])

    def test_deja_en_la_central_el_cambio_que_no_coincide_con_la_rama(self) -> None:
        self.sumar_app()
        toml = self.central / "devkit.toml"
        toml.write_text(toml.read_text(encoding="utf-8") + '\n[proyectos.otro]\nmodo = "privado"\n', encoding="utf-8")
        salida = io.StringIO()

        with redirect_stdout(salida):
            self.assertEqual(0, cli.main(["--central", str(self.central), "save", "app", "--pr"]))

        self.assertIn("[proyectos.otro]", toml.read_text(encoding="utf-8"))
        self.assertIn("devkit.toml", salida.getvalue())
        self.assertNotIn("devkit.lock", git(self.central, "status", "--short"))

    def test_lleva_el_cambio_de_su_tabla_y_no_el_de_otro_proyecto(self) -> None:
        toml = self.central / "devkit.toml"
        texto = toml.read_text(encoding="utf-8").replace('mas = ["laravel"]', 'mas = ["laravel"]\nagentes = ["claude"]')
        toml.write_text(texto + '\n[proyectos.otro]\nmodo = "privado"\n', encoding="utf-8")
        (self.destino / ".claude/rules/tech/laravel.md").write_text("editada\n", encoding="utf-8")

        self.assertEqual(0, self.devkit("save", "demo", "--pr"))

        declaracion = tomllib.loads(self.rama("devkit.toml"))["proyectos"]
        self.assertEqual(["claude"], declaracion["demo"]["agentes"])
        self.assertNotIn("otro", declaracion)

    def test_con_la_tabla_igual_no_toca_devkit_toml(self) -> None:
        (self.destino / ".claude/rules/tech/laravel.md").write_text("editada\n", encoding="utf-8")

        self.assertEqual(0, self.devkit("save", "demo", "--pr"))

        [rama] = ramas_remotas(self.origen)
        cambiados = git(self.origen, "diff", "--name-only", "main", rama).splitlines()
        self.assertEqual(["devkit.lock", "library/tech/backend/laravel.md"], cambiados)


if __name__ == "__main__":
    unittest.main()
