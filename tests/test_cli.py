import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from abitech_devkit import adaptadores, cli, config, maquina


class VerbosTest(unittest.TestCase):
    def test_el_alias_en_espanol_es_el_mismo_verbo(self) -> None:
        for verbo, (alias, _) in cli.VERBOS.items():
            self.assertEqual(verbo, cli.verbo_canonico(alias))
            self.assertEqual(verbo, cli.verbo_canonico(verbo))

    def test_sin_objetivo_es_todo(self) -> None:
        argumentos = cli.construir_parser().parse_args(["estado"])

        self.assertEqual("todo", argumentos.objetivo)

    def test_las_opciones_de_test_pasan_al_probador(self) -> None:
        argumentos = cli.construir_parser().parse_args(["probar", "demo", "--muestras", "3"])

        self.assertEqual(("demo", ["--muestras", "3"]), (argumentos.objetivo, argumentos.opciones))


class EjecucionTest(unittest.TestCase):
    def setUp(self) -> None:
        self.central = Path(tempfile.mkdtemp()) / "central"
        (self.central / "global").mkdir(parents=True)
        (self.central / "devkit.json").write_text(json.dumps({
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": []},
            "projects": {"suelto": {"modo": "privado"}},
        }), encoding="utf-8")
        entorno = mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: "", "XDG_CONFIG_HOME": str(self.central)})
        entorno.start()
        self.addCleanup(entorno.stop)
        self.addCleanup(config.fijar_raiz, config.RAIZ)

    def test_status_recorre_los_destinos_con_el_verbo_del_adaptador(self) -> None:
        llamadas = []
        falso = mock.Mock(ejecutar=lambda accion, etiqueta, _: llamadas.append((accion, etiqueta)) or False)

        with mock.patch.object(adaptadores, "modulo", return_value=falso):
            codigo = cli.main(["--central", str(self.central), "status"])

        self.assertEqual((0, [("estado", "global")]), (codigo, llamadas))

    def test_un_proyecto_sin_destino_en_esta_maquina_lo_explica(self) -> None:
        with self.assertRaises(SystemExit) as error:
            cli.main(["--central", str(self.central), "estado", "suelto"])

        self.assertIn("no tiene destino en esta máquina", str(error.exception))

    def test_probar_un_proyecto_sin_destino_lo_explica(self) -> None:
        with self.assertRaises(SystemExit) as error:
            cli.main(["--central", str(self.central), "probar", "suelto"])

        self.assertIn("no tiene destino en esta máquina", str(error.exception))

    def test_validar_todo_omite_los_proyectos_sin_destino(self) -> None:
        with mock.patch.object(cli.claude, "validar", return_value=False) as validar:
            codigo = cli.main(["--central", str(self.central), "check"])

        self.assertEqual(0, codigo)
        validar.assert_not_called()

    def test_plan_lista_lo_que_crearia_sin_escribir(self) -> None:
        home = Path(tempfile.mkdtemp())
        (self.central / "global/rules/core").mkdir(parents=True)
        (self.central / "global/rules/core/00.md").write_text("regla", encoding="utf-8")
        (self.central / "devkit.json").write_text(json.dumps({
            "global": {"destino": str(home), "rutas": ["rules/core"]}, "projects": {}}), encoding="utf-8")
        salida = io.StringIO()

        with redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "plan"])

        self.assertEqual((1, "global: 1 cambios\n  crear: rules/core/00.md\n"), (codigo, salida.getvalue()))
        self.assertEqual([], list(home.iterdir()))

    def test_plan_sin_cambios_termina_en_cero(self) -> None:
        salida = io.StringIO()

        with redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "planificar"])

        self.assertEqual((0, "global: sin cambios\n"), (codigo, salida.getvalue()))

    def test_doctor_dice_donde_esta_el_central(self) -> None:
        salida = io.StringIO()

        with redirect_stdout(salida):
            cli.main(["--central", str(self.central), "doctor"])

        self.assertIn(f"central  {self.central.resolve()} ok", salida.getvalue())


if __name__ == "__main__":
    unittest.main()
