import io
import os
import re
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from importlib.metadata import version
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from abitech_devkit import __version__, cli, config, maquina, paquetes
from abitech_devkit.errores import DevkitError


def pack_instalado(nombre: str, raiz: Path, distribucion: str, numero: str = "1.2.0") -> SimpleNamespace:
    """Un pack que cumple el contrato, como lo da `paquetes.registrados`."""
    modulo = SimpleNamespace(NOMBRE=nombre, API_VERSION=paquetes.API_VERSION, RAIZ=raiz)
    return SimpleNamespace(name=nombre, value=f"{nombre}_pack", load=lambda: modulo,
                           dist=SimpleNamespace(name=distribucion, version=numero))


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
        self.assertIn(f"abitechdev-devkit-pack=={version('abitechdev-devkit-pack')}\n", requisitos)

    def test_con_el_pack_estandar_lo_declara(self) -> None:
        self.devkit("init", str(self.repositorio))

        self.assertEqual(["estandar"], config.leer_toml(self.repositorio / "devkit.toml")["paquetes"])

    def test_la_plantilla_lleva_el_nombre_de_la_carpeta(self) -> None:
        self.devkit("init", str(self.repositorio))

        archivos = [p for p in self.repositorio.rglob("*") if p.is_file() and ".git" not in p.parts]
        sin_completar = [p for p in archivos if re.search(r"__[A-Z]+__", p.read_text(encoding="utf-8"))]

        self.assertEqual([], sin_completar)
        self.assertIn("acme-devkit-config", (self.repositorio / "README.md").read_text(encoding="utf-8"))
        self.assertTrue((self.repositorio / ".github" / "workflows" / "ci.yml").is_file())
        self.assertTrue((self.repositorio / "projects" / "_plantilla" / "CLAUDE.md").is_file())

    def test_el_readme_lleva_el_diagrama_y_las_reglas_que_reemplazan_al_pack(self) -> None:
        self.devkit("init", str(self.repositorio))

        readme = (self.repositorio / "README.md").read_text(encoding="utf-8")

        self.assertIn('src="docs/diagramas/flujo.svg"', readme)
        self.assertIn("## Reglas propias", readme)
        self.assertIn('extends = ["laravel-inertia-vue"]', readme)
        self.assertNotIn("## Reglas comunes", readme)

    def test_adding_projects_se_queda_fuera_de_los_proyectos(self) -> None:
        self.devkit("init", str(self.repositorio))

        base = config.leer_toml(self.repositorio / "devkit.toml")["global"]

        self.assertIn("skills/adding-projects", base["rutas"])
        self.assertIn("skills/adding-projects", base["rutas_personales"])

    def test_apply_global_no_habilita_plugins_de_terceros(self) -> None:
        home = self.base / "home"
        (home / ".claude").mkdir(parents=True)
        with mock.patch.dict(os.environ, {"HOME": str(home), "USERPROFILE": str(home)}):
            self.devkit("init", str(self.repositorio))
            codigo, salida = self.devkit("apply", "global", "--si")

        ajustes = config.leer_json(home / ".claude/settings.json")
        self.assertEqual(0, codigo, salida)
        self.assertIn("permissions", ajustes)
        self.assertEqual([], [c for c in ("enabledPlugins", "extraKnownMarketplaces") if c in ajustes])

    def rutas(self) -> list[str]:
        return config.leer_toml(self.repositorio / "devkit.toml")["global"]["rutas"]

    def test_rutas_cubre_toda_la_base_del_pack(self) -> None:
        self.devkit("init", str(self.repositorio))
        [pack] = paquetes.raices(["estandar"])
        base = [f"{carpeta.name}/{pieza.name}" if carpeta.name in ("rules", "skills") else carpeta.name
                for carpeta in sorted((pack / "global").iterdir())
                for pieza in (sorted(carpeta.iterdir()) if carpeta.name in ("rules", "skills") else [carpeta])]
        base += ["agents"] if (pack / "agents/claude/agents").is_dir() else []

        self.assertEqual([], [ruta for ruta in base if ruta not in self.rutas()])

    def test_los_subagentes_que_nombra_la_base_llegan_con_rutas(self) -> None:
        self.devkit("init", str(self.repositorio))
        [pack] = paquetes.raices(["estandar"])
        textos = "".join(md.read_text(encoding="utf-8") for md in (pack / "global").rglob("*.md"))
        nombrados = set(re.findall(r"subagente `([\w-]+)`", textos))

        self.assertTrue(nombrados)
        self.assertIn("agents", self.rutas())
        self.assertEqual([], [n for n in sorted(nombrados) if not (pack / f"agents/claude/agents/{n}.md").is_file()])

    def test_trae_codeowners_con_un_marcador(self) -> None:
        self.devkit("init", str(self.repositorio))

        duenos = (self.repositorio / ".github/CODEOWNERS").read_text(encoding="utf-8")

        self.assertIn("* @organizacion/equipo", duenos)

    def test_la_ci_corre_en_todo_pr_sin_guardar_credenciales(self) -> None:
        self.devkit("init", str(self.repositorio))

        flujo = (self.repositorio / ".github/workflows/ci.yml").read_text(encoding="utf-8")

        self.assertNotIn("paths-ignore", flujo)
        self.assertIn("persist-credentials: false", flujo)

    def test_dependabot_sube_las_distribuciones_de_devkit_como_build_devkit(self) -> None:
        self.devkit("init", str(self.repositorio))

        dependabot = (self.repositorio / ".github/dependabot.yml").read_text(encoding="utf-8")

        self.assertIn("prefix: build(devkit)", dependabot)
        self.assertIn('patterns: ["abitechdev-devkit*"]', dependabot)

    def test_el_readme_sigue_los_pasos_de_un_repositorio_en_uso(self) -> None:
        self.devkit("init", str(self.repositorio))

        readme = (self.repositorio / "README.md").read_text(encoding="utf-8")
        secciones = re.findall(r"^## (.+)$", readme, re.MULTILINE)

        self.assertEqual(["Inicio rápido", "Mantener las reglas al día", "Dar de alta un proyecto", "Reglas propias",
                          "Uso", "Cómo funciona", "Documentación", "Estructura", "Contribuir", "Licencia"], secciones)
        self.assertIn("1. Abra Claude Code una vez", readme)
        self.assertIn("devkit save mi-proyecto --pr", readme)
        self.assertNotIn("img.shields.io", readme)
        self.assertRegex(readme.split("## Licencia")[1], r"Copyright © \d{4} acme\. Todos los derechos reservados\.")

    def test_el_readme_no_da_por_creada_la_carpeta_global(self) -> None:
        self.devkit("init", str(self.repositorio))

        readme = (self.repositorio / "README.md").read_text(encoding="utf-8")
        [linea] = [linea for linea in readme.splitlines() if linea.startswith("global/")]

        self.assertFalse((self.repositorio / "global").exists())
        self.assertIn("se crea al reemplazar", linea)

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


class InitSinElPackEstandarTest(unittest.TestCase):
    """`init` con solo el motor o con un pack que no es `estandar`."""

    def setUp(self) -> None:
        self.base = Path(tempfile.mkdtemp())
        self.repositorio = self.base / "acme-devkit-config"
        self.home = self.base / "home"
        entorno = mock.patch.dict(os.environ, {
            maquina.VARIABLE_DEL_CENTRAL: "", "XDG_CONFIG_HOME": str(self.base / "config"),
            "HOME": str(self.home), "USERPROFILE": str(self.home),
        })
        entorno.start()
        self.addCleanup(entorno.stop)
        self.instalados: dict[str, SimpleNamespace] = {}
        registro = mock.patch.object(paquetes, "registrados", side_effect=lambda: self.instalados)
        registro.start()
        self.addCleanup(registro.stop)

    def devkit(self, *argumentos: str) -> tuple[int, str]:
        salida = io.StringIO()
        with redirect_stdout(salida), redirect_stderr(salida):
            codigo = cli.main(list(argumentos))
        return codigo, salida.getvalue()

    def leer(self, relativa: str) -> str:
        return (self.repositorio / relativa).read_text(encoding="utf-8")

    def test_sin_packs_la_base_sale_de_global_con_una_regla_de_ejemplo(self) -> None:
        codigo, salida = self.devkit("init", str(self.repositorio))

        self.assertEqual(0, codigo, salida)
        datos = config.leer_toml(self.repositorio / "devkit.toml")
        self.assertEqual([], datos["paquetes"])
        self.assertNotIn("claves_de_ajustes", datos["global"])
        self.assertNotIn("verificador_de_commits", datos["global"])
        reglas = [r for ruta in datos["global"]["rutas"] for r in (self.repositorio / "global").glob(f"{ruta}*")]
        self.assertTrue(reglas)
        self.assertTrue(all(r.parent.name == "core" and r.read_text(encoding="utf-8").startswith("# ")
                            for r in reglas))

    def test_sin_packs_requirements_fija_solo_el_motor(self) -> None:
        self.devkit("init", str(self.repositorio))

        lineas = [linea for linea in self.leer("requirements.txt").splitlines() if not linea.startswith("#")]

        self.assertEqual([f"abitechdev-devkit=={__version__}"], lineas)

    def test_sin_packs_el_readme_y_la_ci_no_nombran_un_pack(self) -> None:
        self.devkit("init", str(self.repositorio))

        self.assertNotIn("pack estandar", self.leer("README.md"))
        self.assertNotIn("flujo.svg", self.leer("README.md"))
        for relativa in (".github/workflows/ci.yml", ".github/dependabot.yml", "requirements.txt"):
            with self.subTest(relativa=relativa):
                self.assertIsNone(re.search(r"\bpacks?\b", self.leer(relativa), re.IGNORECASE))

    def test_sin_packs_el_readme_explica_las_reglas_comunes_sin_marcas(self) -> None:
        self.devkit("init", str(self.repositorio))

        readme = self.leer("README.md")

        self.assertIsNone(re.search(r"__[A-Z]+__", readme))
        self.assertIn("## Reglas comunes", readme)
        self.assertIn("global/            reglas comunes de la organización", readme)
        self.assertNotIn("extends", readme)

    def test_sin_packs_apply_status_y_check_funcionan(self) -> None:
        (self.home / ".claude").mkdir(parents=True)
        self.devkit("init", str(self.repositorio))

        aplicado = self.devkit("apply", "global", "--si")
        copiadas = list((self.home / ".claude").rglob("*.md"))
        estado = self.devkit("status", "global")
        revision = self.devkit("check")

        self.assertEqual(0, aplicado[0], aplicado[1])
        self.assertEqual(1, len(copiadas))
        self.assertEqual((0, 0), (estado[0], revision[0]), estado[1] + revision[1])

    def test_sin_packs_el_primer_check_sale_sin_avisos(self) -> None:
        self.devkit("init", str(self.repositorio))

        codigo, salida = self.devkit("--central", str(self.repositorio), "check")

        self.assertEqual(0, codigo, salida)
        self.assertIn("global:\n  0 errores, 0 avisos", salida)

    def test_sin_packs_un_proyecto_se_aplica_valida_y_guarda(self) -> None:
        (self.home / ".claude").mkdir(parents=True)
        proyecto = self.base / "mi-app"
        (proyecto / "app").mkdir(parents=True)
        (proyecto / "app/main.py").write_text("", encoding="utf-8")
        self.devkit("init", str(self.repositorio))
        self.devkit("apply", "global", "--si")

        pasos = [self.devkit("add", str(proyecto), "--modo", "compartido"), self.devkit("apply", "mi-app", "--si")]
        regla = proyecto / ".claude/rules/project/dominio.md"
        regla.parent.mkdir(parents=True, exist_ok=True)
        regla.write_text('---\npaths:\n  - "app/**"\n---\n\n# Dominio\n', encoding="utf-8")
        pasos += [self.devkit("check", "mi-app"), self.devkit("save", "mi-app", "--si"), self.devkit("check")]

        self.assertEqual([0] * 5, [codigo for codigo, _ in pasos], "\n".join(salida for _, salida in pasos))
        self.assertIn("0 errores, 0 avisos", pasos[2][1])
        self.assertTrue((self.repositorio / "projects/mi-app/.claude/rules/project/dominio.md").exists())
        self.assertTrue((proyecto / ".claude/rules/core/00-ejemplo.md").exists())

    def test_con_otro_pack_lo_declara_sin_rutas_del_pack(self) -> None:
        self.instalados["acme"] = pack_instalado("acme", self.base / "pack", "acme-devkit-pack")

        codigo, salida = self.devkit("init", str(self.repositorio))

        self.assertEqual(0, codigo, salida)
        datos = config.leer_toml(self.repositorio / "devkit.toml")
        self.assertEqual(["acme"], datos["paquetes"])
        self.assertTrue(all((self.repositorio / "global" / ruta).exists() for ruta in datos["global"]["rutas"]))
        self.assertIn("acme-devkit-pack==1.2.0\n", self.leer("requirements.txt"))

    def test_si_los_packs_chocan_no_escribe_nada(self) -> None:
        registro = mock.patch.object(paquetes, "registrados", side_effect=DevkitError("Dos paquetes registran"))

        with registro:
            codigo, salida = self.devkit("init", str(self.repositorio))

        self.assertEqual(2, codigo)
        self.assertIn("Dos paquetes", salida)
        self.assertFalse(self.repositorio.exists())
        self.assertFalse(maquina.ruta().exists())
