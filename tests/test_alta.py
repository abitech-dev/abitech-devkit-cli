import io
import json
import os
import tempfile
import tomllib
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from test_biblioteca import escribir

from abitech_devkit import alta, biblioteca, cli, config, inicio, maquina, plan

CATALOGO = {
    "tech/laravel": {"detectar": [{"archivo": "composer.json", "dependencia": "laravel/framework"}]},
    "tech/vue": {"detectar": [{"archivo": "package.json", "dependencia": "vue"}]},
}
CABECERA = "# Proyectos de la organización.\n"


class AddTest(unittest.TestCase):
    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp()).resolve()
        self.central, self.proyecto = raiz / "acme-devkit-config", raiz / "mi-app"
        escribir(self.central / "library/catalog.json", json.dumps(CATALOGO))
        for regla in ("laravel", "vue", "seo"):
            escribir(self.central / f"library/tech/web/{regla}.md", f"# {regla}\n")
        escribir(self.central / "profiles/solo-laravel.json", json.dumps({"reglas": ["laravel"]}))
        escribir(self.central / "projects/_plantilla/CLAUDE.md", "# CLAUDE.md\n")
        escribir(self.central / "devkit.toml", CABECERA + f'\n[global]\ndestino = "{(raiz / "home").as_posix()}"\n'
                                               "rutas = []\n")
        self.proyecto.mkdir()
        entorno = mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: "", "XDG_CONFIG_HOME": str(raiz / "xdg")})
        entorno.start()
        self.addCleanup(entorno.stop)

    def add(self, *opciones: str) -> tuple[int, str]:
        salida = io.StringIO()
        with redirect_stdout(salida), redirect_stderr(salida):
            codigo = cli.main(["--central", str(self.central), "add", str(self.proyecto), *opciones])
        return codigo, salida.getvalue()

    def declarado(self) -> dict:
        return tomllib.loads((self.central / "devkit.toml").read_text(encoding="utf-8"))["proyectos"]

    def test_declara_lo_detectado_y_anota_la_carpeta(self) -> None:
        escribir(self.proyecto / "composer.json", json.dumps({"require": {"laravel/framework": "^12"}}))
        escribir(self.proyecto / "package.json", json.dumps({"dependencies": {"vue": "^3"}}))

        codigo, salida = self.add()

        self.assertEqual(0, codigo, salida)
        self.assertEqual({"modo": "privado", "extends": ["solo-laravel"], "mas": ["vue"]}, self.declarado()["mi-app"])
        self.assertEqual(self.proyecto, maquina.expandir(maquina.leer()["destinos"]["mi-app"]))
        self.assertEqual("# CLAUDE.md\n", (self.central / "projects/mi-app/CLAUDE.md").read_text(encoding="utf-8"))
        self.assertIn("devkit apply mi-app", salida)

    def test_un_proyecto_con_configuracion_propia_la_guarda_y_apply_no_la_pisa(self) -> None:
        escribir(self.proyecto / "CLAUDE.md", "# Mi app\n")
        escribir(self.proyecto / ".claude/rules/project/propia.md", "# Propia\n")
        escribir(self.proyecto / ".claude/settings.local.json", "{}\n")

        codigo, salida = self.add()

        self.assertEqual(0, codigo, salida)
        guardado = self.central / "projects/mi-app"
        self.assertEqual("# Mi app\n", (guardado / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertEqual("# Propia\n", (guardado / ".claude/rules/project/propia.md").read_text(encoding="utf-8"))
        self.assertFalse((guardado / ".claude/settings.local.json").exists())
        self.assertIn("ya tiene CLAUDE.md o .claude/", salida)
        cambiados = {cambio.ruta for cambio in plan.calcular(config.cargar(self.central, maquina.leer()), "mi-app")}
        self.assertNotIn(self.proyecto / "CLAUDE.md", cambiados)
        self.assertNotIn(self.proyecto / ".claude/rules/project/propia.md", cambiados)

    def test_un_claude_sin_nada_que_guardar_parte_de_la_plantilla(self) -> None:
        escribir(self.proyecto / ".claude/settings.local.json", "{}\n")

        codigo, salida = self.add()

        self.assertEqual(0, codigo, salida)
        self.assertEqual("# CLAUDE.md\n", (self.central / "projects/mi-app/CLAUDE.md").read_text(encoding="utf-8"))
        self.assertIn("su CLAUDE.md parte de la plantilla", salida)
        self.assertNotIn("en lugar de la plantilla", salida)

    def test_sin_plantilla_parte_de_la_que_trae_devkit(self) -> None:
        (self.central / "projects/_plantilla/CLAUDE.md").unlink()

        codigo, salida = self.add()

        self.assertEqual(0, codigo, salida)
        claude = (self.central / "projects/mi-app/CLAUDE.md").read_text(encoding="utf-8")
        self.assertEqual((inicio.PLANTILLA / "comun" / alta.PLANTILLA).read_text(encoding="utf-8"), claude)
        self.assertIn("mi-app parte de la plantilla de CLAUDE.md que trae devkit", salida)

    def test_con_plantilla_no_nombra_la_de_devkit(self) -> None:
        codigo, salida = self.add()

        self.assertEqual(0, codigo, salida)
        self.assertNotIn("trae devkit", salida)

    def test_conserva_los_comentarios_de_devkit_toml(self) -> None:
        self.add("--perfil", "solo-laravel")

        self.assertTrue((self.central / "devkit.toml").read_text(encoding="utf-8").startswith(CABECERA))

    def test_lo_indicado_pisa_lo_detectado(self) -> None:
        escribir(self.proyecto / "package.json", json.dumps({"dependencies": {"vue": "^3"}}))

        self.add("--perfil", "solo-laravel", "--mas", "seo", "--modo", "compartido", "--nombre", "web")

        self.assertEqual({"modo": "compartido", "extends": ["solo-laravel"], "mas": ["seo"]}, self.declarado()["web"])

    def test_sin_stack_conocido_declara_el_proyecto_sin_reglas(self) -> None:
        codigo, salida = self.add()

        self.assertEqual(0, codigo, salida)
        self.assertEqual({"modo": "privado"}, self.declarado()["mi-app"])
        self.assertIn("no detecta ninguna regla", salida)

    def declarar_sin_carpeta(self) -> str:
        """`mi-app` declarado en `devkit.toml`, como lo deja otra persona del equipo."""
        texto = (self.central / "devkit.toml").read_text(encoding="utf-8") + '\n[proyectos.mi-app]\nmodo = "privado"\n'
        escribir(self.central / "devkit.toml", texto)
        return texto

    def test_un_proyecto_declarado_sin_carpeta_solo_la_anota(self) -> None:
        antes = self.declarar_sin_carpeta()

        codigo, salida = self.add()

        self.assertEqual(0, codigo, salida)
        self.assertEqual(antes, (self.central / "devkit.toml").read_text(encoding="utf-8"))
        self.assertEqual(self.proyecto, maquina.expandir(maquina.leer()["destinos"]["mi-app"]))
        self.assertFalse((self.central / "projects/mi-app").exists())
        self.assertIn("ya está declarado", salida)
        self.assertIn("devkit apply mi-app", salida)

    def sumar_personal(self) -> Path:
        """Una segunda organización, `personal`, con su base, un perfil y su plantilla."""
        personal = self.central.with_name("personal-devkit-config")
        escribir(personal / "devkit.toml", f'[global]\ndestino = "{(personal / "home").as_posix()}"\nrutas = []\n')
        escribir(personal / "profiles/blog.json", json.dumps({"reglas": ["markdown"]}))
        escribir(personal / "library/tech/docs/markdown.md", "# markdown\n")
        escribir(personal / "projects/_plantilla/CLAUDE.md", "# Personal\n")
        maquina.anotar(maquina.ruta(), "organizaciones", "personal", personal.as_posix())
        return personal

    def test_con_varias_organizaciones_declara_en_la_indicada(self) -> None:
        personal = self.sumar_personal()
        antes = (self.central / "devkit.toml").read_text(encoding="utf-8")

        codigo, salida = self.add("--organizacion", "personal", "--perfil", "blog")

        self.assertEqual(0, codigo, salida)
        declarado = tomllib.loads((personal / "devkit.toml").read_text(encoding="utf-8"))["proyectos"]
        self.assertEqual({"modo": "privado", "extends": ["blog"]}, declarado["mi-app"])
        self.assertEqual(antes, (self.central / "devkit.toml").read_text(encoding="utf-8"))
        self.assertEqual("# Personal\n", (personal / "projects/mi-app/CLAUDE.md").read_text(encoding="utf-8"))
        self.assertIn(str(personal / "devkit.toml"), salida)

    def test_con_varias_organizaciones_y_sin_terminal_pide_elegirla(self) -> None:
        personal = self.sumar_personal()
        antes = maquina.ruta().read_text(encoding="utf-8")

        with mock.patch.object(cli.sys, "stdin", mock.Mock(isatty=lambda: False)):
            codigo, salida = self.add()

        self.assertEqual(2, codigo, salida)
        self.assertIn("--organizacion", salida)
        self.assertIn("acme, personal", salida)
        self.assertNotIn("proyectos", tomllib.loads((self.central / "devkit.toml").read_text(encoding="utf-8")))
        self.assertNotIn("proyectos", tomllib.loads((personal / "devkit.toml").read_text(encoding="utf-8")))
        self.assertEqual(antes, maquina.ruta().read_text(encoding="utf-8"))

    def test_con_varias_organizaciones_en_terminal_pregunta_cual(self) -> None:
        personal = self.sumar_personal()

        for respuesta in ("2", "personal"):
            with self.subTest(respuesta=respuesta):
                with mock.patch.object(cli.sys, "stdin", mock.Mock(isatty=lambda: True)), \
                        mock.patch("builtins.input", return_value=respuesta) as pregunta:
                    codigo, salida = self.add("--nombre", f"blog-{respuesta}")

                self.assertEqual(0, codigo, salida)
                self.assertIn("personal", pregunta.call_args.args[0])
                declarados = tomllib.loads((personal / "devkit.toml").read_text(encoding="utf-8"))["proyectos"]
                self.assertIn(f"blog-{respuesta}", declarados)

    def test_una_organizacion_desconocida_lista_las_que_hay(self) -> None:
        for sumar in (False, True):
            with self.subTest(con_dos=sumar):
                if sumar:
                    self.sumar_personal()

                codigo, salida = self.add("--organizacion", "nadie")

                self.assertEqual(2, codigo, salida)
                self.assertIn("nadie", salida)
                self.assertIn("acme", salida)
                self.assertNotIn("proyectos", tomllib.loads((self.central / "devkit.toml").read_text(encoding="utf-8")))

    def test_detect_propone_con_la_biblioteca_de_la_organizacion_indicada(self) -> None:
        personal = self.sumar_personal()
        escribir(personal / "library/catalog.json",
                 json.dumps({"tech/markdown": {"detectar": [{"archivo": "mkdocs.yml"}]}}))
        escribir(self.proyecto / "mkdocs.yml", "site_name: mi-app\n")

        resultados = {}
        for opciones in ((), ("--organizacion", "personal"), ("--organizacion", "nadie")):
            salida = io.StringIO()
            with redirect_stdout(salida), redirect_stderr(salida):
                codigo = cli.main(["--central", str(self.central), "detect", str(self.proyecto), *opciones])
            resultados[opciones[1:]] = (codigo, salida.getvalue())

        self.assertEqual(1, resultados[()][0], resultados[()][1])
        self.assertEqual(0, resultados[("personal",)][0], resultados[("personal",)][1])
        self.assertIn('extends = ["blog"]', resultados[("personal",)][1])
        self.assertEqual(2, resultados[("nadie",)][0])
        self.assertIn("Elija una de acme, personal", resultados[("nadie",)][1])

    def test_con_un_solo_repositorio_la_organizacion_es_opcional(self) -> None:
        codigo, salida = self.add("--organizacion", "acme")

        self.assertEqual(0, codigo, salida)
        self.assertIn("mi-app", self.declarado())

    def test_un_proyecto_declarado_en_otra_organizacion_no_se_mueve(self) -> None:
        personal = self.sumar_personal()
        escribir(personal / "devkit.toml",
                 (personal / "devkit.toml").read_text(encoding="utf-8") + '\n[proyectos.mi-app]\nmodo = "privado"\n')

        codigo, salida = self.add("--organizacion", "acme")

        self.assertEqual(2, codigo, salida)
        self.assertIn(f"mi-app ya está declarado en {personal / 'devkit.toml'}", salida)
        self.assertNotIn("destinos", maquina.leer())

    def test_central_vale_tambien_despues_del_verbo(self) -> None:
        salida = io.StringIO()

        with redirect_stdout(salida), redirect_stderr(salida):
            codigo = cli.main(["add", str(self.proyecto), "--central", str(self.central)])

        self.assertEqual(0, codigo, salida.getvalue())
        self.assertIn("mi-app", self.declarado())

    def test_un_proyecto_de_otra_organizacion_solo_anota_su_carpeta(self) -> None:
        organizacion = self.central.with_name("otra-devkit-config")
        texto = '[proyectos.erp]\nmodo = "privado"\n'
        escribir(organizacion / "devkit.toml", texto)
        maquina.anotar(maquina.ruta(), "organizaciones", "otra", organizacion.as_posix())

        codigo, salida = self.add("--nombre", "erp")

        self.assertEqual(0, codigo, salida)
        self.assertEqual(texto, (organizacion / "devkit.toml").read_text(encoding="utf-8"))
        self.assertNotIn("proyectos", tomllib.loads((self.central / "devkit.toml").read_text(encoding="utf-8")))
        self.assertEqual(self.proyecto, maquina.expandir(maquina.leer()["destinos"]["erp"]))
        self.assertIn(str(organizacion / "devkit.toml"), salida)

    def test_la_misma_carpeta_ya_anotada_sale_con_cero_sin_escribir(self) -> None:
        self.add()
        antes = maquina.ruta().read_text(encoding="utf-8")

        codigo, salida = self.add()

        self.assertEqual(0, codigo, salida)
        self.assertIn("ya está anotada", salida)
        self.assertEqual(antes, maquina.ruta().read_text(encoding="utf-8"))

    def test_otra_carpeta_anotada_para_el_proyecto_lo_detiene(self) -> None:
        self.declarar_sin_carpeta()
        maquina.anotar(maquina.ruta(), "destinos", "mi-app", "C:/otra/mi-app")
        antes = maquina.ruta().read_text(encoding="utf-8")

        codigo, salida = self.add()

        self.assertEqual(2, codigo, salida)
        self.assertIn("ya anota mi-app en C:/otra/mi-app", salida)
        self.assertEqual(antes, maquina.ruta().read_text(encoding="utf-8"))

    def test_cambiar_la_declaracion_de_un_proyecto_declarado_se_rechaza(self) -> None:
        antes = self.declarar_sin_carpeta()

        for opciones in (("--perfil", "solo-laravel"), ("--mas", "seo"), ("--modo", "compartido")):
            with self.subTest(opciones=opciones):
                codigo, salida = self.add(*opciones)

                self.assertEqual(2, codigo, salida)
                self.assertIn("mi-app ya está declarado", salida)
                self.assertIn(opciones[0], salida)
                self.assertEqual(antes, (self.central / "devkit.toml").read_text(encoding="utf-8"))
                self.assertNotIn("destinos", maquina.leer())

    def test_un_perfil_o_una_regla_inexistente_no_escribe_nada(self) -> None:
        antes = (self.central / "devkit.toml").read_text(encoding="utf-8")

        for opciones in (("--perfil", "no-existe"), ("--mas", "no-existe")):
            with self.subTest(opciones=opciones):
                codigo, salida = self.add(*opciones)

                self.assertEqual(2, codigo)
                self.assertIn("no-existe", salida)
                self.assertEqual(antes, (self.central / "devkit.toml").read_text(encoding="utf-8"))
                self.assertFalse((self.central / "projects/mi-app").exists())
                self.assertNotIn("destinos", maquina.leer())

    def test_un_nombre_reservado_pide_otro_con_nombre(self) -> None:
        antes = (self.central / "devkit.toml").read_text(encoding="utf-8")

        for nombre in ("global", "todo", "."):
            with self.subTest(nombre=nombre):
                codigo, salida = self.add("--nombre", nombre)

                self.assertEqual(2, codigo, salida)
                self.assertIn("reservado", salida)
                self.assertIn("--nombre", salida)
                self.assertEqual(antes, (self.central / "devkit.toml").read_text(encoding="utf-8"))
                self.assertNotIn("destinos", maquina.leer())

    def test_una_carpeta_llamada_global_no_redirige_la_base(self) -> None:
        self.proyecto = self.proyecto.with_name("global")
        self.proyecto.mkdir()

        codigo, salida = self.add()

        self.assertEqual(2, codigo, salida)
        self.assertIn("--nombre", salida)
        self.assertNotIn("destinos", maquina.leer())

    def test_un_nombre_fuera_del_patron_no_se_declara(self) -> None:
        for nombre in ("api.v2", "-api", "mi app"):
            with self.subTest(nombre=nombre):
                codigo, salida = self.add(f"--nombre={nombre}")

                self.assertEqual(2, codigo, salida)
                self.assertIn("letras, números, guion y guion bajo", salida)
                self.assertNotIn("proyectos", tomllib.loads((self.central / "devkit.toml").read_text(encoding="utf-8")))

    def requerir_en_cadena(self) -> None:
        """`vue` requiere `seo`, que requiere `accessibility`."""
        escribir(self.central / "library/tech/web/accessibility.md", "# accessibility\n")
        catalogo = {**CATALOGO, "tech/vue": {**CATALOGO["tech/vue"], "requiere": ["tech/seo"]},
                    "tech/seo": {"requiere": ["tech/accessibility"]}}
        escribir(self.central / "library/catalog.json", json.dumps(catalogo))

    def test_lo_detectado_suma_lo_que_requiere_y_check_lo_acepta(self) -> None:
        self.requerir_en_cadena()
        escribir(self.proyecto / "package.json", json.dumps({"dependencies": {"vue": "^3"}}))

        codigo, salida = self.add()

        self.assertEqual(0, codigo, salida)
        self.assertEqual(["accessibility", "seo", "vue"], self.declarado()["mi-app"]["mas"])
        configuracion = config.cargar(self.central, maquina.leer())
        self.assertEqual([], biblioteca.errores_del_proyecto(configuracion, "mi-app"))

    def test_una_eleccion_que_check_rechaza_no_se_escribe(self) -> None:
        self.requerir_en_cadena()
        antes = (self.central / "devkit.toml").read_text(encoding="utf-8")

        codigo, salida = self.add("--mas", "vue")

        self.assertEqual(2, codigo, salida)
        self.assertIn("tech/vue requiere tech/seo", salida)
        self.assertIn("--mas vue accessibility seo", salida)
        self.assertEqual(antes, (self.central / "devkit.toml").read_text(encoding="utf-8"))
        self.assertFalse((self.central / "projects/mi-app").exists())
        self.assertNotIn("destinos", maquina.leer())

    def test_la_sugerencia_para_repetir_conserva_el_perfil(self) -> None:
        self.requerir_en_cadena()

        codigo, salida = self.add("--perfil", "solo-laravel", "--mas", "vue")

        self.assertEqual(2, codigo, salida)
        self.assertIn("Repita con --perfil solo-laravel --mas vue accessibility seo.", salida)

    def test_la_configuracion_resultante_carga(self) -> None:
        self.add("--perfil", "solo-laravel")

        configuracion = config.cargar(self.central, maquina.leer())

        self.assertEqual(str(self.proyecto.as_posix()), configuracion["proyectos"]["mi-app"]["destino"])



class TablaDelProyectoTest(unittest.TestCase):
    TEXTO = ('# Proyectos.\n\n[global]\nrutas = []\n\n[proyectos.app]\nmodo = "privado"\n\n'
             '[proyectos.app.extra]\nclave = 1\n\n# Comentario del siguiente.\n[proyectos."otra app"]\n'
             'modo = "compartido"')

    def test_va_de_su_cabecera_a_la_siguiente_tabla_sin_su_comentario(self) -> None:
        inicio, fin = alta.tabla_del_proyecto(self.TEXTO, "app")
        self.assertEqual('[proyectos.app]\nmodo = "privado"\n\n[proyectos.app.extra]\nclave = 1',
                         self.TEXTO[inicio:fin])

    def test_reconoce_un_nombre_entre_comillas_al_final_sin_salto(self) -> None:
        inicio, fin = alta.tabla_del_proyecto(self.TEXTO, "otra app")
        self.assertEqual('[proyectos."otra app"]\nmodo = "compartido"', self.TEXTO[inicio:fin])

    def test_un_proyecto_sin_tabla_no_tiene_lugar(self) -> None:
        self.assertIsNone(alta.tabla_del_proyecto(self.TEXTO, "ap"))


if __name__ == "__main__":
    unittest.main()
