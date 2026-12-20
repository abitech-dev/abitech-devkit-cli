import io
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from test_inicio import pack_instalado

from abitech_devkit import __version__, cli, config, maquina, paquetes
from abitech_devkit.errores import DevkitError


class DoctorTest(unittest.TestCase):
    def setUp(self) -> None:
        self.central = Path(tempfile.mkdtemp()) / "central"
        (self.central / "global").mkdir(parents=True)
        config.escribir_toml(self.central / "devkit.toml", {
            "global": {"destino": str(Path(tempfile.mkdtemp())), "rutas": []},
        }, "")
        entorno = mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: "", "XDG_CONFIG_HOME": str(self.central)})
        entorno.start()
        self.addCleanup(entorno.stop)
        self.instalados: dict[str, SimpleNamespace] = {}
        registro = mock.patch.object(paquetes, "registrados", side_effect=lambda: self.instalados)
        registro.start()
        self.addCleanup(registro.stop)

    def doctor(self) -> tuple[int, list[str]]:
        salida = io.StringIO()
        with redirect_stdout(salida), redirect_stderr(salida):
            codigo = cli.main(["--central", str(self.central), "doctor"])
        return codigo, salida.getvalue().splitlines()

    def linea(self, etiqueta: str) -> str:
        _, lineas = self.doctor()
        return next((linea for linea in lineas if linea.startswith(f"{etiqueta:<8} ")), "")

    def test_muestra_la_version_del_motor(self) -> None:
        self.assertEqual(f"devkit   {__version__}", self.linea("devkit"))

    def test_sin_machine_toml_dice_que_ningun_proyecto_tiene_carpeta(self) -> None:
        self.assertEqual(f"máquina  {maquina.ruta()} (no existe; ningún proyecto tiene carpeta en esta máquina)",
                         self.linea("máquina"))

    def test_sin_packs_lo_dice(self) -> None:
        self.assertEqual("packs    ninguno instalado", self.linea("packs"))

    def test_muestra_cada_pack_con_su_version_y_si_es_editable(self) -> None:
        self.instalados["acme"] = pack_instalado("acme", self.central, "acme-devkit-pack", "1.2.0")
        self.instalados["base"] = pack_instalado("base", self.central, "base-devkit-pack", "3.0.0")

        with mock.patch.object(paquetes, "es_copia_instalada", side_effect=[False, True]):
            _, lineas = self.doctor()

        packs = [linea for linea in lineas if linea.startswith("pack ")]
        self.assertEqual(["pack     acme 1.2.0, editable (acme-devkit-pack)",
                          "pack     base 3.0.0, instalado (base-devkit-pack)"], packs)

    def test_un_pack_que_no_cumple_el_contrato_falla(self) -> None:
        self.instalados["acme"] = pack_instalado("acme", self.central, "acme-devkit-pack")
        self.instalados["acme"].load = lambda: SimpleNamespace(NOMBRE="acme", API_VERSION=99, RAIZ=self.central)

        codigo, lineas = self.doctor()

        self.assertEqual(1, codigo)
        self.assertTrue(any(linea.startswith("pack     El pack acme cumple la versión 99") for linea in lineas))

    def test_dos_paquetes_con_el_mismo_pack_fallan(self) -> None:
        with mock.patch.object(paquetes, "registrados", side_effect=DevkitError("Dos paquetes registran acme")):
            codigo, lineas = self.doctor()

        self.assertEqual(1, codigo)
        self.assertIn("packs    Dos paquetes registran acme", lineas)

    def test_carga_la_configuracion(self) -> None:
        self.assertEqual("carga    ok", self.linea("carga"))

    def test_nombra_el_repositorio_de_configuracion(self) -> None:
        self.assertEqual(f"config   {self.central.resolve()} ok", self.linea("config"))

    def test_informa_si_la_configuracion_no_carga(self) -> None:
        config.escribir_toml(self.central / "devkit.toml", {
            "paquetes": ["falta"], "global": {"destino": "~/.claude", "rutas": []},
        }, "")

        codigo, lineas = self.doctor()

        self.assertEqual(1, codigo)
        self.assertIn("carga    Pack sin instalar en devkit.toml: falta; instalados: ninguno.", lineas)

    def test_la_version_fijada_coincide(self) -> None:
        (self.central / "requirements.txt").write_text(f"abitechdev-devkit=={__version__}\n", encoding="utf-8")

        self.assertEqual(f"fijada   abitechdev-devkit {__version__} en requirements.txt ok", self.linea("fijada"))

    def test_avisa_si_la_version_fijada_difiere(self) -> None:
        requisitos = self.central / "requirements.txt"
        requisitos.write_text("abitechdev-devkit==0.0.1\nabitechdev-devkit-pack==0.0.1\n", encoding="utf-8")

        linea = self.linea("fijada")

        self.assertIn(f"requirements.txt fija abitechdev-devkit 0.0.1 y está instalada la {__version__}", linea)
        self.assertIn(f"uv tool install --force abitechdev-devkit --with-requirements {requisitos.resolve()}", linea)

    def test_sin_requirements_no_habla_de_version_fijada(self) -> None:
        self.assertEqual("", self.linea("fijada"))

    def test_muestra_el_python_del_path(self) -> None:
        with mock.patch.object(cli, "version_de", side_effect=lambda programa: (f"{programa} 9.9", True)), \
                mock.patch.object(cli.maquina, "python_de_hooks", return_value="python"):
            linea = self.linea("hooks")

        self.assertEqual("hooks    python del PATH, python 9.9", linea)

    def test_avisa_si_el_python_del_path_no_responde(self) -> None:
        # El alias de Microsoft Store existe en el PATH y sale con 9009.
        alias = "C:/WindowsApps/python.exe"
        fallida = subprocess.CompletedProcess([alias, "--version"], 9009, "", "")
        with mock.patch.object(cli.shutil, "which", return_value=alias), \
                mock.patch.object(cli.subprocess, "run", return_value=fallida), \
                mock.patch.object(cli.platform, "system", return_value="Windows"):
            _, lineas = self.doctor()

        posicion = lineas.index(f"hooks    python del PATH, {alias} no responde a --version (sale con 9009)")
        self.assertIn("Los hooks no correrán", lineas[posicion + 1])
        self.assertIn("alias de Microsoft Store", lineas[posicion + 1])

    def doctor_en_linux(self, *, con_python3: bool) -> list[str]:
        """`doctor` en un Linux sin `python` y, si se indica, con `python3`."""
        def which(programa: str) -> str | None:
            return "/usr/bin/python3" if programa == "python3" and con_python3 else None

        responde = subprocess.CompletedProcess(["python3", "--version"], 0, "Python 3.14.0\n", "")
        with mock.patch.object(cli.shutil, "which", side_effect=which), \
                mock.patch.object(cli.subprocess, "run", return_value=responde), \
                mock.patch.object(cli.platform, "system", return_value="Linux"):
            return self.doctor()[1]

    def test_en_linux_con_solo_python3_lo_usa_y_avisa_del_compartido(self) -> None:
        lineas = self.doctor_en_linux(con_python3=True)

        posicion = lineas.index("hooks    python3 del PATH, Python 3.14.0")
        self.assertIn("proyecto compartido", lineas[posicion + 1])
        self.assertIn("sudo apt install python-is-python3", lineas[posicion + 1])

    def test_en_linux_sin_python_no_habla_de_microsoft_store(self) -> None:
        lineas = self.doctor_en_linux(con_python3=False)

        posicion = lineas.index("hooks    python del PATH, no instalado")
        self.assertIn("Los hooks no correrán", lineas[posicion + 1])
        self.assertIn("sudo apt install", lineas[posicion + 1])
        self.assertNotIn("Microsoft Store", "\n".join(lineas))

    def test_no_escribe_nada(self) -> None:
        antes = sorted(p for p in self.central.rglob("*"))

        self.doctor()

        self.assertEqual(antes, sorted(p for p in self.central.rglob("*")))
