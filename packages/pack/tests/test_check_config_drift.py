import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest import mock

from abitech_devkit import cli, maquina, paquetes

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack/global/hooks"))
import check_config_drift

CON_DIFERENCIAS = "mi-app (privado): 2 diferencias\n  distintos: .claude/rules/project/a.md\n"
ATRASADO = ("acme-devkit-config: hay cambios en origin sin traer; "
            "corra `git -C /dev/acme-devkit-config pull`.\n")


def estado(codigo: int, salida: str, error: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(["devkit"], codigo, stdout=salida, stderr=error)


def sin_destino(carpeta: str) -> subprocess.CompletedProcess[str]:
    return estado(2, "", f"Ningún proyecto tiene su destino en {carpeta}; indíquelo por su nombre.\n")


class ResumenTest(unittest.TestCase):
    def test_lee_el_proyecto_y_el_total(self) -> None:
        self.assertEqual(("mi-app", "2"), check_config_drift.resumen(CON_DIFERENCIAS))

    def test_ignora_los_avisos_de_las_organizaciones(self) -> None:
        salida = "organización acme: no está en /x; se omite.\ndemo: 1 diferencia\n"

        self.assertEqual(("demo", "1"), check_config_drift.resumen(salida))

    def test_lee_las_diferencias_de_agents_md(self) -> None:
        salida = "demo (compartido): sin diferencias\ndemo (agents-md): 3 diferencias\n"

        self.assertEqual(("demo", "3"), check_config_drift.resumen(salida))

    def test_sin_resumen_no_hay_aviso(self) -> None:
        self.assertIsNone(check_config_drift.resumen("demo (privado): sin diferencias\n"))


def devkit_en_proceso(argumentos: list[str], cwd: str, **_: Any) -> subprocess.CompletedProcess[str]:
    """Corre la CLI real como la llamaría el hook, en la carpeta indicada."""
    salida, error, previa = io.StringIO(), io.StringIO(), os.getcwd()
    os.chdir(cwd)
    try:
        with redirect_stdout(salida), redirect_stderr(error):
            codigo = cli.main(argumentos[1:])
    finally:
        os.chdir(previa)
    return estado(codigo, salida.getvalue(), error.getvalue())


class SalidaRealDeStatusTest(unittest.TestCase):
    """Las expresiones del hook contra lo que imprime `devkit status`."""

    def setUp(self) -> None:
        self.base = Path(tempfile.mkdtemp()).resolve()
        home = self.base / "home"
        (home / ".claude").mkdir(parents=True)
        parches = [
            mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: "", "XDG_CONFIG_HOME": str(self.base / "config"),
                                         "HOME": str(home), "USERPROFILE": str(home)}),
            mock.patch.object(paquetes, "registrados", return_value={}),
            mock.patch.object(check_config_drift.shutil, "which", return_value="/bin/devkit"),
            # Solo la llamada del hook; el motor usa subprocess para git.
            mock.patch.object(check_config_drift, "subprocess",
                              SimpleNamespace(run=devkit_en_proceso, TimeoutExpired=subprocess.TimeoutExpired)),
        ]
        for parche in parches:
            parche.start()
            self.addCleanup(parche.stop)
        self.proyecto = self.base / "mi-app"
        self.proyecto.mkdir()
        for argumentos in (["init", str(self.base / "acme-devkit-config")], ["apply", "global", "--si"],
                           ["add", str(self.proyecto)], ["apply", "mi-app", "--si"]):
            self.assertEqual(0, devkit_en_proceso(["devkit", *argumentos], str(self.base)).returncode, argumentos)

    def test_lee_el_resumen_de_un_proyecto_con_una_diferencia(self) -> None:
        regla = self.proyecto / ".claude/rules/project/dominio.md"
        regla.parent.mkdir(parents=True, exist_ok=True)
        regla.write_text("# Dominio\n", encoding="utf-8")

        salida = devkit_en_proceso(["devkit", "status", "."], str(self.proyecto)).stdout

        self.assertEqual(("mi-app", "1"), check_config_drift.resumen(salida), salida)
        self.assertIn("(1 diferencia)", check_config_drift.aviso(str(self.proyecto)) or "")

    def test_lee_el_aviso_de_un_repositorio_atrasado(self) -> None:
        with mock.patch.object(cli.git, "esta_atrasado", return_value=True):
            mensaje = check_config_drift.aviso(str(self.proyecto))

        self.assertIn("acme-devkit-config tiene reglas nuevas en origin", mensaje or "")
        self.assertIn("git -C ", mensaje or "")

    def test_reconoce_una_carpeta_que_no_es_de_ningun_proyecto(self) -> None:
        otra = self.base / "otra"
        (otra / ".git").mkdir(parents=True)

        self.assertEqual(check_config_drift.SUGERENCIA, check_config_drift.aviso(str(otra)))


class AvisoTest(unittest.TestCase):
    def setUp(self) -> None:
        encontrar = mock.patch.object(check_config_drift.shutil, "which", return_value="/bin/devkit")
        encontrar.start()
        self.addCleanup(encontrar.stop)

    def test_con_diferencias_nombra_el_proyecto_y_el_comando(self) -> None:
        with mock.patch.object(check_config_drift.subprocess, "run", return_value=estado(1, CON_DIFERENCIAS)) as correr:
            mensaje = check_config_drift.aviso("/proyectos/mi-app")

        self.assertIn("devkit status mi-app", mensaje or "")
        self.assertEqual(["/bin/devkit", "status", "."], correr.call_args.args[0])
        self.assertEqual("/proyectos/mi-app", correr.call_args.kwargs["cwd"])

    def test_un_repositorio_atrasado_pide_traer_los_cambios(self) -> None:
        salida = "mi-app (privado): sin diferencias\n" + ATRASADO
        with mock.patch.object(check_config_drift.subprocess, "run", return_value=estado(1, salida)):
            mensaje = check_config_drift.aviso("/proyectos/mi-app")

        self.assertIn("acme-devkit-config", mensaje or "")
        self.assertIn("git -C /dev/acme-devkit-config pull", mensaje or "")

    def test_atrasado_y_con_diferencias_avisa_las_dos_cosas(self) -> None:
        with mock.patch.object(check_config_drift.subprocess, "run", return_value=estado(1, CON_DIFERENCIAS + ATRASADO)):
            mensaje = check_config_drift.aviso("/proyectos/mi-app")

        self.assertIn("devkit status mi-app", mensaje or "")
        self.assertIn("git -C /dev/acme-devkit-config pull", mensaje or "")

    def test_sin_diferencias_calla(self) -> None:
        with mock.patch.object(check_config_drift.subprocess, "run", return_value=estado(0, "demo: sin diferencias\n")):
            self.assertIsNone(check_config_drift.aviso("/proyectos/demo"))

    def test_fuera_de_un_proyecto_registrado_calla(self) -> None:
        with mock.patch.object(check_config_drift.subprocess, "run", return_value=estado(1, "")):
            self.assertIsNone(check_config_drift.aviso("/otra"))

    def test_si_devkit_tarda_demasiado_calla(self) -> None:
        tarde = subprocess.TimeoutExpired(["devkit"], check_config_drift.SEGUNDOS_DE_ESPERA)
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
