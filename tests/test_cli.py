import io
import os
import re
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from abitech_devkit import adaptadores, cli, config, maquina, paquetes


def enlazar(carpeta: Path, enlace: Path) -> None:
    """Enlace simbólico; en Windows sin privilegios, una unión de carpetas."""
    try:
        os.symlink(carpeta, enlace, target_is_directory=True)
    except OSError:
        if os.name != "nt":
            raise
        import _winapi

        _winapi.CreateJunction(str(carpeta), str(enlace))


def escribir_central(central: Path, datos: dict) -> None:
    """`devkit.toml` del central; el `destino` de cada proyecto va a machine.toml."""
    for nombre, entrada in datos.get("proyectos", {}).items():
        if "destino" in entrada:
            maquina.ruta().parent.mkdir(parents=True, exist_ok=True)
            maquina.anotar(maquina.ruta(), "destinos", nombre, Path(entrada.pop("destino")).as_posix())
    config.escribir_toml(central / "devkit.toml", datos, "")


def error_de(argumentos: list[str]) -> str:
    """Corre `devkit` y devuelve lo que dijo en stderr; exige que salga con 2."""
    errores = io.StringIO()
    with redirect_stderr(errores), redirect_stdout(io.StringIO()):
        codigo = cli.main(argumentos)
    if codigo != 2:
        raise AssertionError(f"devkit salió con {codigo}, no con 2")
    return errores.getvalue()


class VerbosTest(unittest.TestCase):
    def test_central_vale_antes_y_despues_del_verbo(self) -> None:
        for argumentos in (["--central", "x", "status"], ["status", "--central", "x"],
                           ["--central", "y", "status", "--central", "x"], ["doctor", "--central", "x"]):
            with self.subTest(argumentos=argumentos):
                self.assertEqual("x", cli.construir_parser().parse_args(argumentos).central)

    def test_sin_central_queda_sin_indicar(self) -> None:
        self.assertIsNone(cli.construir_parser().parse_args(["status"]).central)

    def test_sin_objetivo_es_todo(self) -> None:
        argumentos = cli.construir_parser().parse_args(["status"])

        self.assertEqual("todo", argumentos.objetivo)

    def test_las_opciones_de_test_pasan_al_probador(self) -> None:
        argumentos = cli.construir_parser().parse_args(["test", "demo", "--muestras", "3"])

        self.assertEqual(("demo", ["--muestras", "3"]), (argumentos.objetivo, argumentos.opciones))

    def test_yes_y_y_son_alias_de_si(self) -> None:
        for argumentos in (["apply", "--yes"], ["apply", "-y"], ["save", "demo", "--yes"], ["save", "-y"]):
            with self.subTest(argumentos=argumentos):
                self.assertTrue(cli.construir_parser().parse_args(argumentos).si)

    def ayuda(self, *argumentos: str) -> str:
        salida = io.StringIO()
        with redirect_stdout(salida), self.assertRaises(SystemExit):
            cli.construir_parser().parse_args([*argumentos, "--help"])
        return salida.getvalue()

    def test_la_ayuda_esta_en_espanol(self) -> None:
        for argumentos in ((), ("status",), ("test",), ("add",)):
            with self.subTest(argumentos=argumentos):
                ayuda = self.ayuda(*argumentos)

                self.assertTrue(ayuda.startswith("uso: devkit"), ayuda)
                self.assertIn("opciones:", ayuda)
                self.assertIn("-h, --help", ayuda)
                self.assertIn("muestra esta ayuda y sale", ayuda)
                for ingles in ("usage:", "options:", "positional arguments", "show this help"):
                    self.assertNotIn(ingles, ayuda)

    def test_cada_verbo_dice_para_que_sirve_y_da_un_ejemplo(self) -> None:
        for verbo in cli.VERBOS:
            with self.subTest(verbo=verbo):
                ayuda = self.ayuda(verbo)

                self.assertIn(cli.VERBOS[verbo].descripcion.split()[0], ayuda)
                self.assertIn(f"ejemplos:\n  devkit {verbo}", ayuda)

    def test_la_ayuda_general_agrupa_los_verbos_por_momento_de_uso(self) -> None:
        ayuda = self.ayuda()

        posiciones = [ayuda.index(f"\n{grupo}:\n") for grupo in ("Empezar", "A diario", "Calidad")]
        self.assertEqual(sorted(posiciones), posiciones)
        for verbo in cli.VERBOS:
            self.assertIn(f"\n  {verbo} ", ayuda)

    def test_sin_verbo_imprime_la_ayuda(self) -> None:
        salida = io.StringIO()

        with redirect_stdout(salida):
            codigo = cli.main([])

        self.assertEqual(0, codigo)
        self.assertTrue(salida.getvalue().startswith("uso: devkit"))
        self.assertIn("A diario:", salida.getvalue())

    def error_de_uso(self, *argumentos: str) -> str:
        errores = io.StringIO()
        with redirect_stderr(errores), self.assertRaises(SystemExit) as salida:
            cli.construir_parser().parse_args(list(argumentos))
        self.assertEqual(2, salida.exception.code)
        return errores.getvalue()

    def test_los_errores_de_uso_estan_en_espanol(self) -> None:
        casos = {("apply", "--json"): "argumentos desconocidos: --json",
                 ("bogus",): "opción no válida: 'bogus' (elija entre ",
                 ("test",): "faltan argumentos: objetivo",
                 ("add", "--nombre"): "argumento --nombre: falta su valor",
                 ("pull",): "pull se llama ahora save"}
        for argumentos, esperado in casos.items():
            with self.subTest(argumentos=argumentos):
                error = self.error_de_uso(*argumentos)

                self.assertIn(esperado, error)
                self.assertIn("uso: devkit", error)
                self.assertIn("devkit", error.splitlines()[-1].split(": error: ")[0])


class EjecucionTest(unittest.TestCase):
    def setUp(self) -> None:
        self.central = Path(tempfile.mkdtemp()) / "central"
        (self.central / "global").mkdir(parents=True)
        config.escribir_toml(self.central / "devkit.toml", {
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": []},
            "proyectos": {"suelto": {"modo": "privado"}},
        }, "")
        entorno = mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: "", "XDG_CONFIG_HOME": str(self.central)})
        entorno.start()
        self.addCleanup(entorno.stop)

    def test_status_recorre_los_destinos_con_el_verbo_del_adaptador(self) -> None:
        llamadas = []
        falso = mock.Mock(ejecutar=lambda accion, etiqueta, _: llamadas.append((accion, etiqueta)) or False)

        with mock.patch.object(adaptadores, "modulo", return_value=falso):
            codigo = cli.main(["--central", str(self.central), "status"])

        self.assertEqual((0, [("status", "global")]), (codigo, llamadas))

    def test_status_avisa_si_el_repositorio_no_trajo_lo_de_origin(self) -> None:
        falso = mock.Mock(ejecutar=lambda *_: False)
        salida = io.StringIO()

        with mock.patch.object(adaptadores, "modulo", return_value=falso), \
                mock.patch.object(cli.git, "esta_atrasado", return_value=True) as atrasado, redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "status"])

        self.assertEqual(1, codigo)
        self.assertIn("central: hay cambios en origin sin traer", salida.getvalue())
        self.assertEqual(self.central.resolve(), atrasado.call_args.args[0])

    def test_status_al_dia_o_sin_red_no_avisa(self) -> None:
        falso = mock.Mock(ejecutar=lambda *_: False)
        for estado in (False, None):
            with self.subTest(atrasado=estado):
                salida = io.StringIO()
                with mock.patch.object(adaptadores, "modulo", return_value=falso), \
                        mock.patch.object(cli.git, "esta_atrasado", return_value=estado), redirect_stdout(salida):
                    codigo = cli.main(["--central", str(self.central), "status"])

                self.assertEqual((0, ""), (codigo, salida.getvalue()))

    def en_la_carpeta(self, carpeta: Path) -> None:
        anterior = Path.cwd()
        os.chdir(carpeta)
        self.addCleanup(os.chdir, anterior)

    def test_el_punto_es_el_proyecto_de_la_carpeta_actual(self) -> None:
        proyecto = Path(tempfile.mkdtemp())
        (proyecto / "app").mkdir()
        escribir_central(self.central, {
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": []},
            "proyectos": {"demo": {"modo": "privado", "destino": str(proyecto)}},
        })
        self.en_la_carpeta(proyecto / "app")
        llamadas = []
        falso = mock.Mock(ejecutar=lambda accion, etiqueta, _: llamadas.append((accion, etiqueta)) or False)

        with mock.patch.object(adaptadores, "modulo", return_value=falso):
            cli.main(["--central", str(self.central), "status", "."])

        self.assertEqual([("status", "demo")], llamadas)

    def test_el_punto_reconoce_un_destino_escrito_por_un_enlace(self) -> None:
        base = Path(tempfile.mkdtemp())
        (base / "real/demo").mkdir(parents=True)
        enlazar(base / "real", base / "enlace")
        escribir_central(self.central, {
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": []},
            "proyectos": {"demo": {"modo": "privado", "destino": str(base / "enlace/demo")}},
        })
        self.en_la_carpeta((base / "real/demo").resolve())
        llamadas = []
        falso = mock.Mock(ejecutar=lambda accion, etiqueta, _: llamadas.append((accion, etiqueta)) or False)

        with mock.patch.object(adaptadores, "modulo", return_value=falso):
            cli.main(["--central", str(self.central), "status", "."])

        self.assertEqual([("status", "demo")], llamadas)

    def test_el_punto_fuera_de_un_proyecto_lo_explica(self) -> None:
        self.en_la_carpeta(Path(tempfile.mkdtemp()))

        mensaje = error_de(["--central", str(self.central), "status", "."])

        self.assertIn("Ningún proyecto tiene su destino en", mensaje)

    def test_save_con_pr_pide_un_proyecto(self) -> None:
        for objetivo in ("todo", "global"):
            with self.subTest(objetivo=objetivo):
                mensaje = error_de(["--central", str(self.central), "save", objetivo, "--pr"])

                self.assertIn("save --pr pide un proyecto", mensaje)

    def test_save_con_pr_lo_hace_la_propuesta(self) -> None:
        proyecto = Path(tempfile.mkdtemp())
        escribir_central(self.central, {
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": []},
            "proyectos": {"demo": {"modo": "privado", "destino": str(proyecto)}},
        })

        with mock.patch.object(cli.propuesta, "proponer", return_value=0) as proponer:
            codigo = cli.main(["--central", str(self.central), "save", "demo", "--pr"])

        self.assertEqual((0, "demo"), (codigo, proponer.call_args.args[1]))

    def test_un_proyecto_sin_destino_en_esta_maquina_lo_explica(self) -> None:
        mensaje = error_de(["--central", str(self.central), "status", "suelto"])

        self.assertIn("no tiene destino en esta máquina", mensaje)
        self.assertIn("`devkit add --nombre suelto`", mensaje)
        self.assertNotIn("[destinos]", mensaje)

    def test_un_error_sale_con_2_y_lo_explica_en_stderr(self) -> None:
        mensaje = error_de(["--central", str(self.central), "status", "inexistente"])

        self.assertIn("Destino desconocido: inexistente", mensaje)

    def test_probar_un_proyecto_sin_destino_lo_explica(self) -> None:
        mensaje = error_de(["--central", str(self.central), "test", "suelto"])

        self.assertIn("no tiene destino en esta máquina", mensaje)

    def test_validar_todo_omite_los_proyectos_sin_destino(self) -> None:
        validador = mock.Mock(spec=["validar"], validar=mock.Mock(return_value=False))
        with mock.patch.object(adaptadores, "modulo", return_value=validador):
            codigo = cli.main(["--central", str(self.central), "check"])

        self.assertEqual(0, codigo)
        validador.validar.assert_not_called()

    def test_check_informa_los_errores_de_un_proyecto_sin_destino(self) -> None:
        config.escribir_toml(self.central / "devkit.toml", {
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": []},
            "proyectos": {"suelto": {"modo": "privado", "mas": ["nada"]}},
        }, "")
        salida = io.StringIO()

        with redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "check"])

        self.assertEqual(1, codigo)
        self.assertIn("suelto (sin destino en esta máquina):", salida.getvalue())
        self.assertIn("«nada» no es una regla, una skill ni un servidor MCP", salida.getvalue())

    def llamadas_de_check(self, proyectos: int) -> tuple[int, int]:
        """Las veces que `check` revisa la organización y recorre una biblioteca."""
        (self.central / "library/tech/backend").mkdir(parents=True, exist_ok=True)
        (self.central / "library/tech/backend/laravel.md").write_text("# Laravel\n", encoding="utf-8")
        config.escribir_toml(self.central / "devkit.toml", {
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": []},
            "proyectos": {f"p{n}": {"modo": "privado", "mas": ["laravel"]} for n in range(proyectos)},
        }, "")
        with mock.patch.object(cli.biblioteca, "revisar_organizacion", wraps=cli.biblioteca.revisar_organizacion) as revisar, \
                mock.patch.object(cli.biblioteca, "indice_de", wraps=cli.biblioteca.indice_de) as indice, \
                mock.patch.object(paquetes, "registrados", return_value={}), redirect_stdout(io.StringIO()):
            cli.main(["--central", str(self.central), "check"])
        return revisar.call_count, indice.call_count

    def test_check_revisa_la_configuracion_una_vez_sea_cual_sea_el_numero_de_proyectos(self) -> None:
        pocos, muchos = self.llamadas_de_check(2), self.llamadas_de_check(8)

        self.assertEqual((1, 1), (pocos[0], muchos[0]))
        self.assertEqual(pocos[1], muchos[1])

    def con_una_regla_larga_en_la_base(self) -> None:
        config.escribir_toml(self.central / "devkit.toml", {
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": ["rules/core"]},
            "proyectos": {"suelto": {"modo": "privado"}},
        }, "")
        (self.central / "global/rules/core").mkdir(parents=True)
        (self.central / "global/rules/core/00-larga.md").write_text("# Larga\n" + "línea\n" * 210, encoding="utf-8")

    def test_check_sin_destinos_valida_la_base_con_el_motor(self) -> None:
        self.con_una_regla_larga_en_la_base()
        salida = io.StringIO()

        with mock.patch.object(paquetes, "registrados", return_value={}), redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "check"])

        self.assertEqual(1, codigo)
        self.assertIn("global:", salida.getvalue())
        self.assertIn("00-larga.md: 212 líneas (máximo 200)", salida.getvalue())

    def test_check_de_un_proyecto_no_valida_la_base(self) -> None:
        self.con_una_regla_larga_en_la_base()
        proyecto = Path(tempfile.mkdtemp())
        escribir_central(self.central, {**config.leer_toml(self.central / "devkit.toml"),
                                        "proyectos": {"demo": {"modo": "privado", "destino": str(proyecto)}}})
        salida = io.StringIO()

        with redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "check", "demo"])

        self.assertEqual(0, codigo, salida.getvalue())

    def test_check_rechaza_las_rutas_de_una_maquina_en_devkit_toml(self) -> None:
        config.escribir_toml(self.central / "devkit.toml", {
            "global": {"destino": "~/.claude", "rutas": [], "espejos": ["//wsl/home"]},
            "proyectos": {"suelto": {"modo": "privado", "destino": "C:/dev/suelto"}},
        }, "")
        salida = io.StringIO()

        with mock.patch.object(adaptadores, "modulo", return_value=mock.Mock(spec=[])), redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "check"])

        self.assertEqual(1, codigo)
        self.assertIn("proyectos.suelto.destino es de una máquina; va en machine.toml", salida.getvalue())
        self.assertIn("global.espejos es de una máquina; va en machine.toml", salida.getvalue())

    def check_con_global(self, tabla: dict) -> tuple[int, str]:
        escribir_central(self.central, {
            "global": tabla, "proyectos": {"demo": {"modo": "privado", "destino": tempfile.mkdtemp()}}})
        salida = io.StringIO()
        with redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "check"])
        return codigo, salida.getvalue()

    def test_check_sin_rutas_en_global_lo_informa_sin_traza(self) -> None:
        codigo, salida = self.check_con_global({"destino": str(Path(tempfile.mkdtemp()))})

        self.assertEqual(1, codigo)
        self.assertIn("falta «rutas»", salida)

    def test_check_sin_destino_en_global_lo_informa_sin_traza(self) -> None:
        codigo, salida = self.check_con_global({"rutas": []})

        self.assertEqual(1, codigo)
        self.assertIn("falta «destino»", salida)

    def con_dos_agentes(self) -> None:
        """`demo` con destino, servido por `claude` y `agents-md`."""
        escribir_central(self.central, {
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": [], "agentes": ["claude", "agents-md"]},
            "proyectos": {"demo": {"modo": "privado", "destino": str(Path(tempfile.mkdtemp()))}},
        })

    def test_check_valida_con_cada_agente_activo_que_sabe_validar(self) -> None:
        self.con_dos_agentes()
        validador = mock.Mock(spec=["validar"], validar=mock.Mock(return_value=True))
        modulos = {"claude": validador, "agents-md": mock.Mock(spec=[])}

        with mock.patch.object(adaptadores, "modulo", side_effect=modulos.__getitem__), \
                redirect_stdout(io.StringIO()):
            codigo = cli.main(["--central", str(self.central), "check", "demo"])

        self.assertEqual(1, codigo)
        validador.validar.assert_called_once()

    def test_check_suma_al_resumen_los_errores_de_otro_agente(self) -> None:
        self.con_dos_agentes()
        validador = mock.Mock(spec=["validar"], validar=mock.Mock(return_value=False))
        revisor = mock.Mock(spec=["errores"], errores=mock.Mock(return_value=["AGENTS.md pesa de más"]))
        modulos = {"claude": validador, "agents-md": revisor}
        salida = io.StringIO()

        with mock.patch.object(adaptadores, "modulo", side_effect=modulos.__getitem__), redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "check", "demo"])

        self.assertEqual(1, codigo)
        self.assertIn("  ERROR  AGENTS.md pesa de más", salida.getvalue())
        recibida = validador.validar.call_args.args[0]
        self.assertEqual(["AGENTS.md pesa de más"], recibida["errores_de_configuracion"])

    def test_test_prueba_con_cada_agente_activo_que_sabe_probar(self) -> None:
        self.con_dos_agentes()
        probador = mock.Mock(spec=["probar"], probar=mock.Mock(return_value=False))
        modulos = {"claude": mock.Mock(spec=[]), "agents-md": probador}

        with mock.patch.object(adaptadores, "modulo", side_effect=modulos.__getitem__):
            codigo = cli.main(["--central", str(self.central), "test", "demo", "--muestras", "3"])

        self.assertEqual(0, codigo)
        self.assertEqual(["--muestras", "3"], probador.probar.call_args.args[2])

    def test_test_sin_un_agente_que_sepa_probar_lo_explica(self) -> None:
        self.con_dos_agentes()

        with mock.patch.object(adaptadores, "modulo", return_value=mock.Mock(spec=[])):
            mensaje = error_de(["--central", str(self.central), "test", "demo"])

        self.assertIn("ningún agente de demo sabe probar", mensaje)

    def test_test_sin_packs_sale_con_2_y_lo_explica(self) -> None:
        escribir_central(self.central, {
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": []},
            "proyectos": {"demo": {"modo": "privado", "destino": str(Path(tempfile.mkdtemp()))}},
        })
        errores = io.StringIO()

        with mock.patch.object(paquetes, "registrados", return_value={}), redirect_stderr(errores), \
                redirect_stdout(io.StringIO()):
            codigo = cli.main(["--central", str(self.central), "test", "demo"])

        self.assertEqual(2, codigo)
        self.assertIn("ningún pack de su organización trae el probador", errores.getvalue())
        self.assertNotIn("Traceback", errores.getvalue())

    def con_un_nombre_desconocido(self) -> Path:
        """Un proyecto que pide `tech/python` en lugar de `python`."""
        proyecto = Path(tempfile.mkdtemp())
        (self.central / "library/tech/backend").mkdir(parents=True)
        (self.central / "library/tech/backend/python.md").write_text("regla", encoding="utf-8")
        escribir_central(self.central, {
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": []},
            "proyectos": {"demo": {"modo": "privado", "destino": str(proyecto), "mas": ["tech/python"]}},
        })
        return proyecto

    def test_un_nombre_desconocido_en_mas_detiene_el_plan_sin_escribir(self) -> None:
        proyecto = self.con_un_nombre_desconocido()

        for verbo in ("status", "plan", "apply"):
            with self.subTest(verbo=verbo):
                mensaje = error_de(["--central", str(self.central), verbo, "demo",
                                    *(["--si"] if verbo == "apply" else [])])

                self.assertIn("«tech/python» no es una regla, una skill ni un servidor MCP", mensaje)
        self.assertEqual([], list(proyecto.iterdir()))

    def test_el_resumen_de_check_cuenta_los_errores_de_configuracion(self) -> None:
        self.con_un_nombre_desconocido()
        salida = io.StringIO()

        with redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "check", "demo"])

        self.assertEqual(1, codigo)
        self.assertIn("«tech/python» no es una regla, una skill ni un servidor MCP", salida.getvalue())
        self.assertRegex(salida.getvalue(), r"\n  1 error, \d+ avisos?\n")

    def test_check_muestra_los_errores_que_no_son_de_un_proyecto(self) -> None:
        (self.central / "library/tech").mkdir(parents=True)
        (self.central / "library/tech/suelta.md").write_text("regla", encoding="utf-8")
        salida = io.StringIO()

        with redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "check"])

        self.assertEqual(1, codigo)
        self.assertIn("tech/suelta.md no tiene familia", salida.getvalue())

    def con_una_regla(self) -> Path:
        """Un global vacío al que `apply` le crearía una regla."""
        home = Path(tempfile.mkdtemp())
        (self.central / "global/rules/core").mkdir(parents=True)
        (self.central / "global/rules/core/00.md").write_text("regla", encoding="utf-8")
        config.escribir_toml(self.central / "devkit.toml", {
            "global": {"destino": str(home), "rutas": ["rules/core"]}, "proyectos": {}}, "")
        return home

    def con_ajustes_propios(self) -> Path:
        """Un global con una regla y un settings.json de la persona que
        difiere del repositorio en `permissions` y `hooks`."""
        home = self.con_una_regla()
        config.escribir_toml(self.central / "devkit.toml", {
            "global": {"destino": str(home), "rutas": ["rules/core"],
                       "claves_de_ajustes": ["permissions", "hooks"]}, "proyectos": {}}, "")
        config.escribir_json(self.central / "agents/claude/settings.json",
                             {"permissions": {"allow": ["Bash(git:*)"]}, "hooks": {"Stop": []}})
        config.escribir_json(home / "settings.json", {"permissions": {"allow": ["Bash(ls:*)"]}, "model": "opus"})
        return home

    def test_plan_dice_que_claves_de_un_json_cambian(self) -> None:
        self.con_ajustes_propios()
        salida = io.StringIO()

        with redirect_stdout(salida):
            cli.main(["--central", str(self.central), "plan", "global"])

        self.assertIn("  cambiar: settings.json (permissions, hooks)\n", salida.getvalue())
        self.assertIn("  crear: rules/core/00.md\n", salida.getvalue())

    def aplicar(self, *opciones: str, terminal: bool = False, respuesta: str = "") -> tuple[int, str]:
        salida = io.StringIO()
        with redirect_stdout(salida), mock.patch.object(cli.sys.stdin, "isatty", return_value=terminal), \
                mock.patch("builtins.input", return_value=respuesta):
            codigo = cli.main(["--central", str(self.central), "apply", *opciones])
        return codigo, salida.getvalue()

    def test_apply_sin_terminal_ni_si_muestra_el_plan_y_no_escribe(self) -> None:
        home = self.con_una_regla()

        codigo, salida = self.aplicar()

        self.assertEqual(1, codigo)
        self.assertIn("crear: rules/core/00.md", salida)
        self.assertIn("--si", salida)
        self.assertEqual([], list(home.iterdir()))

    def test_apply_con_si_aplica_sin_preguntar(self) -> None:
        home = self.con_una_regla()

        codigo, salida = self.aplicar("--si")

        self.assertEqual(0, codigo)
        self.assertIn("crear: rules/core/00.md", salida)
        self.assertEqual("regla", (home / "rules/core/00.md").read_text(encoding="utf-8"))

    def test_apply_en_terminal_aplica_solo_si_se_confirma(self) -> None:
        home = self.con_una_regla()

        self.assertEqual(1, self.aplicar(terminal=True, respuesta="n")[0])
        self.assertFalse((home / "rules").exists())
        self.assertEqual(0, self.aplicar(terminal=True, respuesta="s")[0])
        self.assertTrue((home / "rules/core/00.md").exists())

    def test_apply_en_terminal_acepta_y_como_respuesta(self) -> None:
        home = self.con_una_regla()

        self.assertEqual(0, self.aplicar(terminal=True, respuesta="y")[0])
        self.assertTrue((home / "rules/core/00.md").exists())

    def test_apply_sin_respuesta_no_escribe(self) -> None:
        # En Windows el dispositivo nulo dice ser una terminal y no responde.
        home = self.con_una_regla()
        salida = io.StringIO()

        with redirect_stdout(salida), mock.patch.object(cli.sys.stdin, "isatty", return_value=True), \
                mock.patch("builtins.input", side_effect=EOFError):
            codigo = cli.main(["--central", str(self.central), "apply"])

        self.assertEqual(1, codigo)
        self.assertIn("--si", salida.getvalue())
        self.assertEqual([], list(home.iterdir()))

    def test_ctrl_c_en_la_confirmacion_sale_con_130_sin_traza(self) -> None:
        home = self.con_una_regla()
        errores = io.StringIO()

        with redirect_stdout(io.StringIO()), redirect_stderr(errores), \
                mock.patch.object(cli.sys.stdin, "isatty", return_value=True), \
                mock.patch("builtins.input", side_effect=KeyboardInterrupt):
            codigo = cli.main(["--central", str(self.central), "apply"])

        self.assertEqual(130, codigo)
        self.assertIn("Interrumpido; nada más se escribió.", errores.getvalue())
        self.assertNotIn("Traceback", errores.getvalue())
        self.assertEqual([], list(home.iterdir()))

    def guardar(self, *opciones: str, terminal: bool = False, respuesta: str = "") -> tuple[int, str]:
        salida = io.StringIO()
        with redirect_stdout(salida), mock.patch.object(cli.sys.stdin, "isatty", return_value=terminal), \
                mock.patch("builtins.input", return_value=respuesta):
            codigo = cli.main(["--central", str(self.central), "save", "global", *opciones])
        return codigo, salida.getvalue()

    def con_una_regla_editada(self) -> Path:
        """Un global con la regla editada, otra nueva y sin una que el repositorio tiene."""
        home = self.con_una_regla()
        (home / "rules/core").mkdir(parents=True)
        (home / "rules/core/00.md").write_text("editada", encoding="utf-8")
        (home / "rules/core/01.md").write_text("nueva", encoding="utf-8")
        (self.central / "global/rules/core/02.md").write_text("vieja", encoding="utf-8")
        return home

    def test_save_sin_terminal_ni_si_muestra_lo_que_guardaria_y_no_escribe(self) -> None:
        self.con_una_regla_editada()

        codigo, salida = self.guardar()

        self.assertEqual(1, codigo)
        self.assertIn(f"global: 3 cambios en {self.central.resolve()}", salida)
        self.assertIn("  cambiar: global/rules/core/00.md\n", salida)
        self.assertIn("  crear: global/rules/core/01.md\n", salida)
        self.assertIn("  borrar: global/rules/core/02.md\n", salida)
        self.assertIn("ATENCIÓN: se borra 1 archivo del repositorio", salida)
        self.assertIn("use --si para guardar", salida)
        self.assertEqual("regla", (self.central / "global/rules/core/00.md").read_text(encoding="utf-8"))
        self.assertTrue((self.central / "global/rules/core/02.md").exists())

    def test_save_con_si_guarda_sin_preguntar(self) -> None:
        self.con_una_regla_editada()

        codigo, _ = self.guardar("--si")

        self.assertEqual(0, codigo)
        self.assertEqual("editada", (self.central / "global/rules/core/00.md").read_text(encoding="utf-8"))
        self.assertFalse((self.central / "global/rules/core/02.md").exists())

    def test_save_en_terminal_guarda_solo_si_se_confirma(self) -> None:
        self.con_una_regla_editada()

        codigo, salida = self.guardar(terminal=True, respuesta="n")
        self.assertEqual((1, "regla"), (codigo, (self.central / "global/rules/core/00.md").read_text(encoding="utf-8")))
        self.assertIn("Nada escrito.", salida)
        self.assertEqual(0, self.guardar(terminal=True, respuesta="s")[0])
        self.assertEqual("editada", (self.central / "global/rules/core/00.md").read_text(encoding="utf-8"))

    def test_save_sin_cambios_no_pregunta(self) -> None:
        home = self.con_una_regla()
        (home / "rules/core").mkdir(parents=True)
        (home / "rules/core/00.md").write_text("regla", encoding="utf-8")

        self.assertEqual((0, "global: sin cambios\n"), self.guardar())

    def respaldos(self) -> Path:
        return self.central / "devkit" / "respaldos"

    def test_apply_respalda_el_archivo_que_borra(self) -> None:
        home = self.con_una_regla()
        (home / "rules/core").mkdir(parents=True)
        (home / "rules/core/99-mia.md").write_text("mía", encoding="utf-8")

        codigo, salida = self.aplicar("--si")

        self.assertEqual(0, codigo)
        self.assertFalse((home / "rules/core/99-mia.md").exists())
        [fechada] = self.respaldos().iterdir()
        self.assertRegex(fechada.name, r"^\d{8}-\d{6}$")
        self.assertEqual("mía", (fechada / "global/rules/core/99-mia.md").read_text(encoding="utf-8"))
        self.assertIn(f"Respaldo de 1 archivo en {fechada}.", salida)

    def test_dos_apply_en_el_mismo_segundo_no_comparten_respaldo(self) -> None:
        home = self.con_una_regla()
        (home / "rules/core").mkdir(parents=True)
        instante = cli.datetime(2026, 12, 18, 12, 0, 0)

        with mock.patch.object(cli, "datetime", wraps=cli.datetime) as reloj:
            reloj.now.return_value = instante
            for contenido in ("primera", "segunda"):
                (home / "rules/core/99-mia.md").write_text(contenido, encoding="utf-8")
                self.assertEqual(0, self.aplicar("--si")[0])

        respaldada = {c.name: (c / "global/rules/core/99-mia.md").read_text(encoding="utf-8")
                      for c in self.respaldos().iterdir()}
        self.assertEqual({"20261218-120000": "primera", "20261218-120000-2": "segunda"}, respaldada)

    def test_apply_respalda_el_settings_json_que_cambia(self) -> None:
        home = self.con_ajustes_propios()
        previo = (home / "settings.json").read_bytes()

        self.assertEqual(0, self.aplicar("--si")[0])

        [fechada] = self.respaldos().iterdir()
        self.assertEqual(previo, (fechada / "global/settings.json").read_bytes())
        self.assertEqual("opus", config.leer_json(home / "settings.json")["model"])

    def test_apply_que_solo_crea_no_deja_respaldo(self) -> None:
        self.con_una_regla()

        codigo, salida = self.aplicar("--si")

        self.assertEqual(0, codigo)
        self.assertFalse(self.respaldos().exists())
        self.assertNotIn("Respaldo", salida)

    def test_apply_sin_confirmar_no_deja_respaldo(self) -> None:
        home = self.con_ajustes_propios()

        self.assertEqual(1, self.aplicar(terminal=True, respuesta="n")[0])

        self.assertFalse(self.respaldos().exists())
        self.assertEqual("opus", config.leer_json(home / "settings.json")["model"])

    def test_plan_avisa_cuantos_archivos_borra_y_que_apply_los_respalda(self) -> None:
        home = self.con_una_regla()
        (home / "rules/core").mkdir(parents=True)
        (home / "rules/core/98-mia.md").write_text("mía", encoding="utf-8")
        (home / "rules/core/99-mia.md").write_text("mía", encoding="utf-8")
        salida = io.StringIO()

        with redirect_stdout(salida):
            cli.main(["--central", str(self.central), "plan", "global"])

        self.assertIn(f"  ATENCIÓN: se borran 2 archivos; apply los respalda antes en {self.respaldos()}.\n",
                      salida.getvalue())

    def test_plan_que_borra_un_archivo_lo_dice_en_singular(self) -> None:
        home = self.con_una_regla()
        (home / "rules/core").mkdir(parents=True)
        (home / "rules/core/99-mia.md").write_text("mía", encoding="utf-8")
        salida = io.StringIO()

        with redirect_stdout(salida):
            cli.main(["--central", str(self.central), "plan", "global"])

        self.assertIn("  ATENCIÓN: se borra 1 archivo; apply lo respalda antes en", salida.getvalue())

    def test_apply_sin_cambios_no_pide_confirmacion(self) -> None:
        codigo, salida = self.aplicar(terminal=True, respuesta="n")

        self.assertEqual((0, "global: sin cambios\n"), (codigo, salida))

    def test_plan_lista_lo_que_crearia_sin_escribir(self) -> None:
        home = self.con_una_regla()
        salida = io.StringIO()

        with redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "plan"])

        self.assertEqual((1, "global: 1 cambio\n  crear: rules/core/00.md\n"), (codigo, salida.getvalue()))
        self.assertEqual([], list(home.iterdir()))

    def test_plan_sin_cambios_termina_en_cero(self) -> None:
        salida = io.StringIO()

        with redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "plan"])

        self.assertEqual((0, "global: sin cambios\n"), (codigo, salida.getvalue()))

    def test_apply_global_crea_el_destino_que_falta(self) -> None:
        home = self.con_una_regla()
        home.rmdir()

        codigo, salida = self.aplicar("global", "--si")

        self.assertEqual(0, codigo)
        self.assertIn("crear: rules/core/00.md", salida)
        self.assertEqual("regla", (home / "rules/core/00.md").read_text(encoding="utf-8"))

    def test_plan_y_status_del_global_sin_destino_dicen_lo_que_falta(self) -> None:
        home = self.con_una_regla()
        home.rmdir()

        for verbo, linea in (("plan", "  crear: rules/core/00.md\n"),
                             ("status", "  solo en el repositorio: rules/core/00.md\n")):
            with self.subTest(verbo=verbo):
                salida = io.StringIO()
                with redirect_stdout(salida), mock.patch.object(cli.git, "esta_atrasado", return_value=False):
                    codigo = cli.main(["--central", str(self.central), verbo, "global"])

                self.assertEqual(1, codigo)
                self.assertIn(linea, salida.getvalue())
        self.assertFalse(home.exists())

    def con_carpetas_que_faltan(self) -> tuple[Path, Path]:
        """El proyecto `demo` y un espejo de la base anotados en carpetas que no existen."""
        faltan = Path(tempfile.mkdtemp())
        proyecto, espejo = faltan / "demo", faltan / "espejo"
        config.escribir_toml(self.central / "devkit.toml", {
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": []},
            "proyectos": {"demo": {"modo": "privado"}}}, "")
        maquina.ruta().parent.mkdir(parents=True, exist_ok=True)
        maquina.ruta().write_text(f'espejos = ["{espejo.as_posix()}"]\n\n[destinos]\ndemo = "{proyecto.as_posix()}"\n',
                                  encoding="utf-8")
        return proyecto, espejo

    def test_un_proyecto_nombrado_sin_carpeta_sale_con_2_y_dice_como_corregirlo(self) -> None:
        proyecto, _ = self.con_carpetas_que_faltan()

        for verbo in ("status", "plan", "apply", "save"):
            with self.subTest(verbo=verbo):
                mensaje = error_de(["--central", str(self.central), verbo, "demo"])

                self.assertIn(f"demo: la carpeta {proyecto.resolve()} no existe.", mensaje)
                self.assertIn(f"[destinos] de {maquina.ruta()}", mensaje)
        self.assertFalse(proyecto.exists())

    def test_un_espejo_que_no_existe_detiene_el_global_nombrado(self) -> None:
        _, espejo = self.con_carpetas_que_faltan()

        mensaje = error_de(["--central", str(self.central), "apply", "global", "--si"])

        self.assertIn(f"global: el espejo {espejo.resolve()} no existe", mensaje)
        self.assertIn(f"espejos en {maquina.ruta()}", mensaje)
        self.assertFalse(espejo.exists())

    def test_save_global_no_revisa_los_espejos_que_no_lee(self) -> None:
        _, espejo = self.con_carpetas_que_faltan()
        errores = io.StringIO()

        with redirect_stdout(io.StringIO()), redirect_stderr(errores):
            codigo = cli.main(["--central", str(self.central), "save", "global"])

        self.assertEqual((0, ""), (codigo, errores.getvalue()))
        self.assertFalse(espejo.exists())

    def test_en_todo_se_omiten_con_aviso_el_proyecto_y_el_espejo_sin_carpeta(self) -> None:
        proyecto, espejo = self.con_carpetas_que_faltan()

        codigo, salida = self.aplicar("--si")

        self.assertEqual(0, codigo)
        self.assertIn(f"demo: el destino {proyecto.resolve()} no existe; se omite.", salida)
        self.assertFalse(proyecto.exists() or espejo.exists())

    def test_los_avisos_de_stderr_salen_en_utf8(self) -> None:
        with redirect_stdout(io.StringIO()), mock.patch.object(cli.sys, "stderr") as error:
            cli.main(["--central", str(self.central), "doctor"])

        error.reconfigure.assert_called_with(encoding="utf-8")

    def test_join_anota_el_central_y_lista_los_proyectos_sin_carpeta(self) -> None:
        salida = io.StringIO()

        with redirect_stdout(salida):
            codigo = cli.main(["join", str(self.central)])

        self.assertEqual(0, codigo)
        self.assertEqual(self.central.resolve(), maquina.expandir(maquina.leer()["central"]))
        self.assertIn("suelto", salida.getvalue())
        self.assertIn("En la carpeta de cada proyecto que tenga clonado, corra `devkit add`", salida.getvalue())
        self.assertNotIn("[destinos]", salida.getvalue())

    def test_join_de_otra_organizacion_la_suma_a_la_maquina(self) -> None:
        organizacion = self.central.parent / "acme-devkit-config"
        config.escribir_toml(organizacion / "devkit.toml", {"proyectos": {"erp": {"modo": "privado"}}}, "")
        cli.main(["join", str(self.central)])
        salida = io.StringIO()

        with redirect_stdout(salida):
            codigo = cli.main(["join", str(organizacion)])

        self.assertEqual(0, codigo)
        datos = maquina.leer()
        self.assertEqual(self.central.resolve(), maquina.expandir(datos["central"]))
        self.assertEqual(organizacion.resolve(), maquina.expandir(datos["organizaciones"]["acme"]))
        self.assertIn("acme", salida.getvalue())
        self.assertIn("erp", salida.getvalue())


class ConfiguracionInvalidaTest(unittest.TestCase):
    """Un error de devkit.toml detiene el verbo antes de escribir."""

    def setUp(self) -> None:
        self.central = Path(tempfile.mkdtemp()) / "central"
        self.destino = Path(tempfile.mkdtemp())
        (self.central / "global").mkdir(parents=True)
        entorno = mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: "", "XDG_CONFIG_HOME": str(self.central)})
        entorno.start()
        self.addCleanup(entorno.stop)

    def escribir(self, proyectos: str, extra: str = "") -> None:
        destino = self.destino.as_posix()
        maquina.ruta().parent.mkdir(parents=True, exist_ok=True)
        for nombre in re.findall(r"^\[proyectos\.([\w-]+)\]$", proyectos, re.MULTILINE):
            maquina.anotar(maquina.ruta(), "destinos", nombre, Path(tempfile.mkdtemp()).as_posix())
        (self.central / "devkit.toml").write_text(
            f'{extra}[global]\ndestino = "{destino}"\nrutas = []\n\n{proyectos}', encoding="utf-8")

    def detener(self, *argumentos: str) -> str:
        return error_de(["--central", str(self.central), *argumentos])

    def test_un_modo_mal_escrito_no_se_aplica_como_privado(self) -> None:
        self.escribir('[proyectos.demo]\nmodo = "publico"\n')

        mensaje = self.detener("apply", "demo", "--si")

        self.assertIn("demo.modo: «publico» no es privado ni compartido", mensaje)
        self.assertEqual([], list(self.destino.iterdir()))

    def test_un_perfil_que_no_existe_se_informa_sin_traza(self) -> None:
        self.escribir('[proyectos.demo]\nmodo = "privado"\nextends = ["nada"]\n')

        self.assertIn("demo: el perfil «nada» no existe en profiles/", self.detener("plan", "demo"))

    def test_una_tabla_desconocida_detiene_el_verbo(self) -> None:
        self.escribir('[proyectos.demo]\nmodo = "privado"\n', extra="[globla]\n\n")

        self.assertIn("devkit.toml: clave desconocida «globla»", self.detener("plan", "global"))

    def test_un_devkit_toml_mal_escrito_dice_archivo_y_linea_sin_traza(self) -> None:
        self.escribir('[proyectos.demo\nmodo = "privado"\n')

        mensaje = self.detener("plan", "demo")

        self.assertIn(f"{self.central.resolve() / 'devkit.toml'}: TOML mal escrito en la línea 5", mensaje)
        self.assertNotIn("Traceback", mensaje)

    def test_un_perfil_json_mal_escrito_dice_archivo_y_linea_sin_traza(self) -> None:
        self.escribir('[proyectos.demo]\nmodo = "privado"\nextends = ["roto"]\n')
        perfil = self.central / "profiles" / "roto.json"
        perfil.parent.mkdir()
        perfil.write_text('{\n  "reglas": ["php",]\n}\n', encoding="utf-8")

        mensaje = self.detener("plan", "demo")

        # La columna del error de JSON cambia entre versiones de Python.
        self.assertIn(f"{perfil.resolve()}: JSON mal escrito en la línea 2, columna", mensaje)
        self.assertNotIn("Traceback", mensaje)

    def test_el_error_de_otro_proyecto_no_detiene_este(self) -> None:
        self.escribir('[proyectos.demo]\nmodo = "privado"\n\n[proyectos.roto]\nmodo = "publico"\n')

        with redirect_stdout(io.StringIO()):
            codigo = cli.main(["--central", str(self.central), "plan", "global"])

        self.assertEqual(0, codigo)


class BloqueoDelPackTest(unittest.TestCase):
    """`check` falla si `devkit.lock` no corresponde a la biblioteca de los packs."""

    def setUp(self) -> None:
        self.central = Path(tempfile.mkdtemp()) / "central"
        self.pack = Path(tempfile.mkdtemp()) / "pack"
        (self.central / "global").mkdir(parents=True)
        for capa, regla in ((self.pack, "laravel"), (self.central, "propia")):
            (capa / "library/tech/backend").mkdir(parents=True)
            (capa / f"library/tech/backend/{regla}.md").write_text(f"# {regla}\n", encoding="utf-8")
        config.escribir_toml(self.central / "devkit.toml", {
            "paquetes": ["falso"],
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": []},
            "proyectos": {"demo": {"modo": "privado", "mas": ["laravel", "propia"]}},
        }, "")
        for parche in (mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: "",
                                                    "XDG_CONFIG_HOME": str(self.central)}),
                       mock.patch.object(paquetes, "raices", return_value=[self.pack])):
            parche.start()
            self.addCleanup(parche.stop)
        cli.biblioteca.escribir_bloqueo(config.cargar(self.central), "demo")

    def check(self) -> tuple[int, str]:
        salida = io.StringIO()
        with redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "check"])
        return codigo, salida.getvalue()

    def test_con_el_bloqueo_al_dia_pasa(self) -> None:
        codigo, salida = self.check()

        self.assertEqual(0, codigo, salida)

    def test_falla_si_el_pack_cambio_una_pieza_adoptada(self) -> None:
        (self.pack / "library/tech/backend/laravel.md").write_text("# laravel 2\n", encoding="utf-8")

        codigo, salida = self.check()

        self.assertEqual(1, codigo)
        self.assertIn("devkit.lock no corresponde a los packs instalados en tech/laravel.md", salida)
        self.assertIn("devkit apply demo", salida)

    def test_un_proyecto_sin_huella_aun_no_esta_desfasado(self) -> None:
        for bloqueo in ("version = 1\n", None):
            with self.subTest(bloqueo=bloqueo):
                if bloqueo is None:
                    (self.central / "devkit.lock").unlink()
                else:
                    (self.central / "devkit.lock").write_text(bloqueo, encoding="utf-8")

                codigo, salida = self.check()

                self.assertEqual(0, codigo, salida)
                self.assertNotIn("devkit.lock", salida)

    def test_la_biblioteca_del_central_puede_ir_por_delante_de_lo_adoptado(self) -> None:
        (self.central / "library/tech/backend/propia.md").write_text("# propia 2\n", encoding="utf-8")

        codigo, salida = self.check()

        self.assertEqual(0, codigo, salida)


class SaveSobreUnPackTest(unittest.TestCase):
    """`save` no escribe en un pack instalado, que la próxima versión pisaría."""

    def setUp(self) -> None:
        self.central = Path(tempfile.mkdtemp()) / "central"
        self.pack, self.home = Path(tempfile.mkdtemp()) / "pack", Path(tempfile.mkdtemp())
        (self.central / "global").mkdir(parents=True)
        (self.pack / "global/rules").mkdir(parents=True)
        (self.pack / "global/rules/a.md").write_text("del pack\n", encoding="utf-8")
        (self.home / "rules").mkdir()
        (self.home / "rules/a.md").write_text("editada\n", encoding="utf-8")
        (self.central / "devkit.toml").write_text(
            f'paquetes = ["falso"]\n\n[global]\ndestino = "{self.home.as_posix()}"\nrutas = ["rules/a.md"]\n',
            encoding="utf-8")
        for parche in (mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: "",
                                                    "XDG_CONFIG_HOME": str(self.central)}),
                       mock.patch.object(paquetes, "raices", return_value=[self.pack])):
            parche.start()
            self.addCleanup(parche.stop)

    def guardar(self) -> int:
        with redirect_stdout(io.StringIO()):
            return cli.main(["--central", str(self.central), "save", "global", "--si"])

    def test_se_detiene_sin_tocar_el_pack_instalado(self) -> None:
        with mock.patch.object(paquetes, "es_copia_instalada", return_value=True):
            mensaje = error_de(["--central", str(self.central), "save", "global", "--si"])

        self.assertIn("rules", mensaje)
        self.assertIn("a.md", mensaje)
        self.assertEqual("del pack\n", (self.pack / "global/rules/a.md").read_text(encoding="utf-8"))

    def test_save_con_pr_se_detiene_antes_de_la_propuesta(self) -> None:
        proyecto = Path(tempfile.mkdtemp())
        escribir_central(self.central, {
            "paquetes": ["falso"],
            "global": {"destino": self.home.as_posix(), "rutas": ["rules/a.md"]},
            "proyectos": {"demo": {"modo": "privado", "destino": str(proyecto)}},
        })
        pisada = [("cambiar", self.pack / "global/rules/a.md")]
        with (mock.patch.object(paquetes, "es_copia_instalada", return_value=True),
              mock.patch.object(cli.plan, "guardados", return_value=pisada),
              mock.patch.object(cli.propuesta, "proponer") as proponer):
            mensaje = error_de(["--central", str(self.central), "save", "demo", "--pr"])

        self.assertIn("pack instalado", mensaje)
        proponer.assert_not_called()

    def test_guarda_en_un_pack_editable(self) -> None:
        with mock.patch.object(paquetes, "es_copia_instalada", return_value=False):
            self.assertEqual(0, self.guardar())

        self.assertEqual("editada\n", (self.pack / "global/rules/a.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
