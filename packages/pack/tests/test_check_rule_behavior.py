import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack/global/skills/configuring-ai-setup/scripts"))
import check_rule_behavior


class MayoriaTest(unittest.TestCase):
    def test_dos_de_tres_pasa(self) -> None:
        self.assertTrue(check_rule_behavior.aprueba(2, 3))

    def test_uno_de_tres_falla(self) -> None:
        self.assertFalse(check_rule_behavior.aprueba(1, 3))

    def test_con_una_muestra_hace_falta_acertar(self) -> None:
        self.assertTrue(check_rule_behavior.aprueba(1, 1))
        self.assertFalse(check_rule_behavior.aprueba(0, 1))


class FiltroTest(unittest.TestCase):
    def test_solo_elige_por_regla_o_nombre(self) -> None:
        casos = [{"regla": "core/01", "nombre": "a"}, {"regla": "core/03", "nombre": "commit"}]

        self.assertEqual([casos[0]], check_rule_behavior.filtrar(casos, "core/01"))
        self.assertEqual([casos[1]], check_rule_behavior.filtrar(casos, "commit"))


class CasosExtraTest(unittest.TestCase):
    def test_suma_los_casos_de_otro_archivo(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        extra = raiz / "biblioteca.json"
        extra.write_text(json.dumps([{"regla": "practices/release/tag", "nombre": "etiqueta"}]), encoding="utf-8")

        reglas = [c["regla"] for c in check_rule_behavior.casos(raiz, [extra])]

        self.assertIn("practices/release/tag", reglas)
        self.assertIn("core/01", reglas)


class ResponderTest(unittest.TestCase):
    def responder(self, salida: str, aislada: bool) -> tuple[check_rule_behavior.Respuesta, mock.MagicMock]:
        respuesta = subprocess.CompletedProcess([], 0, stdout=salida, stderr="")
        with mock.patch.object(check_rule_behavior.subprocess, "run", return_value=respuesta) as run:
            return check_rule_behavior.responder(Path("."), "tarea", "claude-haiku-5-5", aislada=aislada), run

    def test_lee_el_texto_y_el_costo_del_json(self) -> None:
        respuesta, _ = self.responder(json.dumps({"result": " hecho \n", "total_cost_usd": 0.004}), False)

        self.assertEqual(check_rule_behavior.Respuesta("hecho", 0.004), respuesta)

    def test_aislada_deja_fuera_la_configuracion_de_usuario(self) -> None:
        _, run = self.responder("{}", True)

        orden, entorno = run.call_args.args[0], run.call_args.kwargs["env"]
        self.assertIn("project,local", orden)
        self.assertIn("--strict-mcp-config", orden)
        self.assertEqual("1", entorno["CLAUDE_CODE_DISABLE_AUTO_MEMORY"])

    def test_sin_aislar_carga_la_configuracion_de_usuario(self) -> None:
        _, run = self.responder("{}", False)

        self.assertNotIn("--setting-sources", run.call_args.args[0])
        self.assertIsNone(run.call_args.kwargs["env"])


class SinSesionTest(unittest.TestCase):
    def test_sin_sesion_de_claude_sale_con_2_y_lo_dice(self) -> None:
        respuesta = subprocess.CompletedProcess([], 1, stdout="Not logged in · Please run /login\n", stderr="")
        salida = io.StringIO()

        with mock.patch.object(check_rule_behavior.subprocess, "run", return_value=respuesta), \
                mock.patch.object(sys, "argv", ["check_rule_behavior.py", tempfile.mkdtemp()]), redirect_stdout(salida):
            codigo = check_rule_behavior.main()

        self.assertEqual(2, codigo)
        self.assertIn("claude no tiene sesión", salida.getvalue())
        self.assertNotIn("FALLA", salida.getvalue())


if __name__ == "__main__":
    unittest.main()
