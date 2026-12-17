import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack/global/hooks"))
import check_config_drift

CON_DIFERENCIAS = "eliseactas (privado): 2 diferencias\n  distintos: .claude/rules/project/a.md\n"
ATRASADO = ("tecnovo-devkit-config: hay cambios en origin sin traer; "
            "corra `git -C /dev/tecnovo-devkit-config pull`.\n")


def estado(codigo: int, salida: str, error: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(["devkit"], codigo, stdout=salida, stderr=error)


def sin_destino(carpeta: str) -> subprocess.CompletedProcess[str]:
    return estado(2, "", f"Ningún proyecto tiene su destino en {carpeta}; indíquelo por su nombre.\n")


class ResumenTest(unittest.TestCase):
    def test_lee_el_proyecto_y_el_total(self) -> None:
        self.assertEqual(("eliseactas", "2"), check_config_drift.resumen(CON_DIFERENCIAS))

    def test_ignora_los_avisos_de_las_organizaciones(self) -> None:
        salida = "organización tecnovo: no está en /x; se omite.\ndemo: 1 diferencias\n"

        self.assertEqual(("demo", "1"), check_config_drift.resumen(salida))

    def test_lee_las_diferencias_de_agents_md(self) -> None:
        salida = "demo (compartido): sin diferencias\ndemo (agents-md): 3 diferencias\n"

        self.assertEqual(("demo", "3"), check_config_drift.resumen(salida))

    def test_sin_resumen_no_hay_aviso(self) -> None:
        self.assertIsNone(check_config_drift.resumen("demo (privado): sin diferencias\n"))


class AvisoTest(unittest.TestCase):
    def setUp(self) -> None:
        encontrar = mock.patch.object(check_config_drift.shutil, "which", return_value="/bin/devkit")
        encontrar.start()
        self.addCleanup(encontrar.stop)

    def test_con_diferencias_nombra_el_proyecto_y_el_comando(self) -> None:
        with mock.patch.object(check_config_drift.subprocess, "run", return_value=estado(1, CON_DIFERENCIAS)) as correr:
            mensaje = check_config_drift.aviso("/proyectos/eliseactas")

        self.assertIn("devkit status eliseactas", mensaje or "")
        self.assertEqual(["/bin/devkit", "status", "."], correr.call_args.args[0])
        self.assertEqual("/proyectos/eliseactas", correr.call_args.kwargs["cwd"])

    def test_un_repositorio_atrasado_pide_traer_los_cambios(self) -> None:
        salida = "eliseactas (privado): sin diferencias\n" + ATRASADO
        with mock.patch.object(check_config_drift.subprocess, "run", return_value=estado(1, salida)):
            mensaje = check_config_drift.aviso("/proyectos/eliseactas")

        self.assertIn("tecnovo-devkit-config", mensaje or "")
        self.assertIn("git -C /dev/tecnovo-devkit-config pull", mensaje or "")

    def test_atrasado_y_con_diferencias_avisa_las_dos_cosas(self) -> None:
        with mock.patch.object(check_config_drift.subprocess, "run", return_value=estado(1, CON_DIFERENCIAS + ATRASADO)):
            mensaje = check_config_drift.aviso("/proyectos/eliseactas")

        self.assertIn("devkit status eliseactas", mensaje or "")
        self.assertIn("git -C /dev/tecnovo-devkit-config pull", mensaje or "")

    def test_sin_diferencias_calla(self) -> None:
        with mock.patch.object(check_config_drift.subprocess, "run", return_value=estado(0, "demo: sin diferencias\n")):
            self.assertIsNone(check_config_drift.aviso("/proyectos/demo"))

    def test_fuera_de_un_proyecto_registrado_calla(self) -> None:
        with mock.patch.object(check_config_drift.subprocess, "run", return_value=estado(1, "")):
            self.assertIsNone(check_config_drift.aviso("/otra"))

    def test_si_devkit_tarda_demasiado_calla(self) -> None:
        tarde = subprocess.TimeoutExpired(["devkit"], check_config_drift.ESPERA)
        with mock.patch.object(check_config_drift.subprocess, "run", side_effect=tarde):
            self.assertIsNone(check_config_drift.aviso("/proyectos/demo"))

    def test_un_repositorio_sin_configuracion_sugiere_darlo_de_alta(self) -> None:
        with tempfile.TemporaryDirectory() as carpeta:
            (Path(carpeta) / ".git").mkdir()
            with mock.patch.object(check_config_drift.subprocess, "run", return_value=sin_destino(carpeta)):
                mensaje = check_config_drift.aviso(carpeta)

        self.assertIn("devkit detect", mensaje or "")
        self.assertIn("agrega este proyecto a devkit", mensaje or "")

    def test_una_carpeta_sin_git_y_sin_configuracion_calla(self) -> None:
        with tempfile.TemporaryDirectory() as carpeta:
            with mock.patch.object(check_config_drift.subprocess, "run", return_value=sin_destino(carpeta)):
                self.assertIsNone(check_config_drift.aviso(carpeta))

    def test_otro_error_de_devkit_calla(self) -> None:
        with tempfile.TemporaryDirectory() as carpeta:
            (Path(carpeta) / ".git").mkdir()
            fallo = estado(2, "", "No se encontró devkit.toml.\n")
            with mock.patch.object(check_config_drift.subprocess, "run", return_value=fallo):
                self.assertIsNone(check_config_drift.aviso(carpeta))

    def test_sin_devkit_instalado_calla(self) -> None:
        with mock.patch.object(check_config_drift.shutil, "which", return_value=None):
            self.assertIsNone(check_config_drift.aviso("/proyectos/demo"))


if __name__ == "__main__":
    unittest.main()
