import io
import subprocess
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from test_paquetes import Registro, pack

from abitech_devkit import biblioteca, cli, config, plan
from abitech_devkit.adaptadores import claude
from abitech_devkit.errores import DevkitError


def escribir(ruta: Path, texto: str = "x") -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


class DosOrganizacionesTest(Registro):
    """`acme` es la principal y `personal` la segunda; cada una con su base,
    un proyecto compartido y lo que el otro no tiene."""

    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp()).resolve()
        self.acme, self.personal = raiz / "acme-devkit-config", raiz / "personal-devkit-config"
        self.home, self.pack = raiz / "home", raiz / "pack"
        self.api, self.blog = raiz / "acme-api", raiz / "blog"
        self.registrar(pack("base", self.pack))
        for repositorio, proyecto, extra in ((self.acme, "acme-api", {}),
                                             (self.personal, "blog", {"extends": ["blog"]})):
            config.escribir_toml(repositorio / "devkit.toml", {
                "global": {"destino": str(self.home / ".claude"), "rutas": ["rules/core"]},
                "proyectos": {proyecto: {"modo": "compartido", **extra}}}, "")
            escribir(repositorio / "projects" / proyecto / "CLAUDE.md", f"# {proyecto}\n")
        escribir(self.acme / "global/rules/core/00-acme.md", "regla interna de acme\n")
        escribir(self.acme / "global/rules/core/04-idioma.md", "REEMPLAZO-DE-ACME\n")
        escribir(self.personal / "global/rules/core/04-idioma.md", "DE-PERSONAL\n")
        escribir(self.personal / "global/rules/core/30-mis-gustos.md", "mis gustos\n")
        config.escribir_json(self.personal / "profiles/blog.json", {"reglas": ["markdown"]})
        escribir(self.personal / "library/tech/docs/markdown.md", "markdown\n")
        for proyecto in (self.api, self.blog):
            proyecto.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=proyecto, check=True)
        (self.home / ".claude").mkdir(parents=True)
        self.maquina = {"central": str(self.acme), "organizaciones": {"personal": str(self.personal)},
                        "destinos": {"global": str(self.home / ".claude"), "acme-api": str(self.api),
                                     "blog": str(self.blog)}}

    def cargar(self, central: Path | None = None) -> dict:
        with redirect_stdout(io.StringIO()):
            return config.cargar(central or self.acme, self.maquina)

    def calcular(self, configuracion: dict, etiqueta: str) -> list[plan.Cambio]:
        with redirect_stdout(io.StringIO()):
            return plan.calcular(configuracion, etiqueta)

    def restaurar(self, configuracion: dict, etiqueta: str) -> None:
        with redirect_stdout(io.StringIO()):
            plan.restaurar(configuracion, etiqueta)

    def reglas_de_la_base(self, proyecto: Path) -> dict[str, str]:
        carpeta = proyecto / ".claude/rules/core"
        return {a.name: a.read_text(encoding="utf-8") for a in sorted(carpeta.glob("*.md"))}

    def test_el_compartido_de_la_segunda_no_recibe_la_base_de_la_principal(self) -> None:
        self.restaurar(self.cargar(), "blog")

        self.assertEqual({"04-idioma.md": "DE-PERSONAL\n", "30-mis-gustos.md": "mis gustos\n"},
                         self.reglas_de_la_base(self.blog))

    def test_el_compartido_de_la_principal_no_recibe_la_base_de_la_segunda(self) -> None:
        self.restaurar(self.cargar(), "acme-api")

        self.assertEqual({"00-acme.md": "regla interna de acme\n", "04-idioma.md": "REEMPLAZO-DE-ACME\n"},
                         self.reglas_de_la_base(self.api))

    def test_un_perfil_y_la_biblioteca_de_la_segunda_valen_en_sus_proyectos(self) -> None:
        configuracion = self.cargar()

        self.assertEqual([], biblioteca.errores_del_proyecto(configuracion, "blog"))
        self.restaurar(configuracion, "blog")
        self.assertEqual("markdown\n", (self.blog / ".claude/rules/tech/markdown.md").read_text(encoding="utf-8"))

    def editar_personal(self, editar) -> None:
        datos = config.leer_toml(self.personal / "devkit.toml")
        editar(datos)
        config.escribir_toml(self.personal / "devkit.toml", datos, "")

    def test_los_packs_que_declara_la_segunda_valen_en_sus_proyectos(self) -> None:
        escribir(self.pack / "library/tech/web/vue.md", "vue del pack\n")
        self.editar_personal(lambda datos: datos.update(paquetes=["base"]) or datos["proyectos"]["blog"].update(mas=["vue"]))

        configuracion = self.cargar()

        self.assertEqual([], biblioteca.errores_del_proyecto(configuracion, "blog"))
        self.restaurar(configuracion, "blog")
        self.assertTrue((self.blog / ".claude/rules/tech/vue.md").exists())

    def test_el_plan_de_un_proyecto_no_depende_de_cual_es_la_principal(self) -> None:
        for etiqueta, suya in (("blog", self.personal), ("acme-api", self.acme)):
            with self.subTest(proyecto=etiqueta):
                desde_la_principal = self.calcular(self.cargar(), etiqueta)
                desde_la_suya = self.calcular(self.cargar(suya), etiqueta)

                self.assertEqual(desde_la_suya, desde_la_principal)

    def test_la_base_global_suma_las_dos_y_la_principal_gana(self) -> None:
        self.restaurar(self.cargar(), "global")

        self.assertEqual({"00-acme.md": "regla interna de acme\n", "04-idioma.md": "REEMPLAZO-DE-ACME\n",
                          "30-mis-gustos.md": "mis gustos\n"},
                         self.reglas_de_la_base(self.home))

    def test_la_base_global_trae_lo_del_pack_que_declara_la_segunda(self) -> None:
        escribir(self.pack / "global/skills/del-pack/SKILL.md", "del pack\n")
        self.editar_personal(lambda datos: datos.update(paquetes=["base"]) or datos["global"]["rutas"].append("skills/del-pack"))

        self.restaurar(self.cargar(), "global")

        self.assertTrue((self.home / ".claude/skills/del-pack/SKILL.md").exists())

    def test_un_error_de_la_otra_organizacion_no_detiene_al_proyecto(self) -> None:
        config.escribir_json(self.personal / "profiles/roto.json", {"reglas": ["no-existe"]})
        configuracion = self.cargar()

        cli.exigir_configuracion_valida(configuracion, "acme-api")
        with self.assertRaisesRegex(Exception, "no-existe"):
            cli.exigir_configuracion_valida(configuracion, "blog")

    def test_desde_la_segunda_no_avisa_de_los_proyectos_de_la_principal(self) -> None:
        self.maquina["destinos"]["fantasma"] = str(self.home / "fantasma")
        salida = io.StringIO()

        with redirect_stdout(salida):
            config.cargar(self.personal, self.maquina)

        self.assertIn("destinos de proyectos que no existen: fantasma\n", salida.getvalue())
        self.assertNotIn("acme-api", salida.getvalue())

    def test_revisa_el_devkit_toml_de_cada_organizacion_tal_como_esta_escrito(self) -> None:
        self.editar_personal(lambda datos: datos.update(clave_rara=1))

        errores = biblioteca.revisar(self.cargar())

        self.assertIn(f"{self.personal / 'devkit.toml'}: clave desconocida «clave_rara»", errores)

    def test_lo_de_una_maquina_en_devkit_toml_dice_donde_va(self) -> None:
        def con_rutas_de_maquina(datos: dict) -> None:
            datos["global"]["espejos"] = ["//wsl/home"]
            datos["organizaciones"] = {"acme": "../acme-devkit-config"}
            datos["proyectos"]["blog"]["destino"] = str(self.blog)
        self.editar_personal(con_rutas_de_maquina)
        del self.maquina["destinos"]["blog"]

        configuracion = self.cargar()
        errores = biblioteca.revisar(configuracion)

        archivo = self.personal / "devkit.toml"
        for clave in ("global.espejos", "organizaciones", "proyectos.blog.destino"):
            self.assertIn(f"{archivo}: {clave} es de una máquina; va en machine.toml", errores)
        self.assertEqual([], [error for error in errores if "clave desconocida" in error])
        self.assertEqual(["blog"], configuracion["sin_destino"])
        self.assertNotIn("espejos", configuracion["global"])

    def test_las_organizaciones_de_devkit_toml_no_se_cargan(self) -> None:
        del self.maquina["organizaciones"]
        datos = config.leer_toml(self.acme / "devkit.toml")
        datos["organizaciones"] = {"personal": "../personal-devkit-config"}
        config.escribir_toml(self.acme / "devkit.toml", datos, "")

        configuracion = self.cargar()

        self.assertEqual(["acme-api"], list(configuracion["projects"]))

    def test_una_organizacion_sin_global_usa_su_contexto_y_da_error(self) -> None:
        self.editar_personal(lambda datos: datos.pop("global"))
        configuracion = self.cargar()
        suya = config.organizacion_de(configuracion, "blog")

        self.assertEqual(["markdown"], biblioteca.eleccion(suya, "blog")["reglas"])
        self.assertEqual(self.personal / "library/tech/nueva.md",
                         claude.ruta_nueva_en_la_biblioteca(suya["contexto"], "rules/tech/nueva.md"))
        self.assertNotIn(self.personal / "global", configuracion["contexto"].capas("global"))
        creados = {cambio.ruta for cambio in self.calcular(configuracion, "blog")}
        self.assertNotIn(self.blog / ".claude/rules/core/00-acme.md", creados)
        self.assertIn(self.blog / ".claude/rules/tech/markdown.md", creados)
        cli.exigir_configuracion_valida(configuracion, "acme-api")
        with self.assertRaisesRegex(DevkitError, "personal-devkit-config.devkit.toml: falta «global»"):
            cli.exigir_configuracion_valida(configuracion, "blog")

    def repositorios_consultados(self, objetivo: str) -> list[Path]:
        configuracion = self.cargar()
        with mock.patch.object(cli.git, "esta_atrasado", return_value=False) as atrasado, \
                redirect_stdout(io.StringIO()):
            cli.estado(objetivo, configuracion)
        return sorted(llamada.args[0] for llamada in atrasado.call_args_list)

    def test_status_de_un_proyecto_solo_consulta_el_repositorio_de_su_organizacion(self) -> None:
        self.assertEqual([self.personal], self.repositorios_consultados("blog"))
        self.assertEqual([self.acme], self.repositorios_consultados("acme-api"))

    def test_status_de_todo_consulta_cada_organizacion_aunque_le_falte_global(self) -> None:
        self.editar_personal(lambda datos: datos.pop("global"))

        self.assertEqual(sorted([self.acme, self.personal]), self.repositorios_consultados("todo"))

    def test_en_la_base_global_los_packs_de_la_principal_ganan_a_la_segunda(self) -> None:
        escribir(self.pack / "global/rules/core/05-pack.md", "DEL-PACK-DE-ACME\n")
        escribir(self.personal / "global/rules/core/05-pack.md", "DE-PERSONAL\n")
        datos = config.leer_toml(self.acme / "devkit.toml")
        datos["paquetes"] = ["base"]
        config.escribir_toml(self.acme / "devkit.toml", datos, "")

        self.restaurar(self.cargar(), "global")

        self.assertEqual("DEL-PACK-DE-ACME\n", self.reglas_de_la_base(self.home)["05-pack.md"])

    def validar(self, etiqueta: str) -> tuple[bool, str]:
        configuracion, salida = self.cargar(), io.StringIO()
        with redirect_stdout(salida):
            fallo = claude.validar(config.organizacion_de(configuracion, etiqueta), etiqueta)
        return fallo, salida.getvalue()

    def test_check_de_un_proyecto_no_valida_la_base_de_otra_organizacion(self) -> None:
        escribir(self.personal / "global/rules/core/30-mis-gustos.md", "# Gustos\n" + "línea\n" * 205)
        for etiqueta in ("global", "acme-api"):
            self.restaurar(self.cargar(), etiqueta)

        fallo, salida = self.validar("acme-api")

        self.assertFalse(fallo, salida)
        self.assertNotIn("30-mis-gustos", salida)

    def test_check_valida_la_regla_de_su_base_editada_en_la_carpeta_global(self) -> None:
        for etiqueta in ("global", "acme-api", "blog"):
            self.restaurar(self.cargar(), etiqueta)
        escribir(self.home / ".claude/rules/core/00-acme.md", "# Acme\n" + "línea\n" * 205)

        self.assertTrue(self.validar("acme-api")[0])
        self.assertNotIn("00-acme", self.validar("blog")[1])
