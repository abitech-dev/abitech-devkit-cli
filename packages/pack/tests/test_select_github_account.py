import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any
from unittest import mock

from abitech_devkit import propuesta

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack/global/hooks"))
import select_github_account


def resultado(codigo: int, salida: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(["x"], codigo, stdout=salida, stderr="")


def maquina(remoto: str | None, cuentas: set[str]) -> Any:
    """Un `subprocess.run` falso con el remoto `origin` y las cuentas de `gh`."""
    def correr(orden: list[str], **_: Any) -> subprocess.CompletedProcess[str]:
        if orden[-3:] == ["remote", "get-url", "origin"]:
            return resultado(0, f"{remoto}\n") if remoto else resultado(2)
        if orden[1:4] == ["auth", "token", "-u"]:
            return resultado(0, "gho_x\n") if orden[4] in cuentas else resultado(1)
        raise AssertionError(orden)
    return correr


class CandidatasTest(unittest.TestCase):
    def test_el_alias_ssh_va_antes_que_el_dueno(self) -> None:
        self.assertEqual(["acme-dev", "AcmeOrg"],
                         select_github_account.candidatas("git@github-acme-dev:AcmeOrg/app.git"))

    def test_lee_el_dueno_de_una_url_https(self) -> None:
        self.assertEqual(["acme"], select_github_account.candidatas("https://github.com/acme/app.git"))

    def test_lee_el_dueno_de_una_url_ssh_con_esquema(self) -> None:
        self.assertEqual(["acme"], select_github_account.candidatas("ssh://git@github.com/acme/app"))

    def test_un_remoto_que_no_es_de_github_no_da_cuentas(self) -> None:
        self.assertEqual([], select_github_account.candidatas("git@gitlab.com:acme/app.git"))

    def test_descarta_un_nombre_que_no_es_de_cuenta(self) -> None:
        self.assertEqual([], select_github_account.candidatas("git@github.com:$(rm -rf ~)/app.git"))


class MismoCriterioQueElMotorTest(unittest.TestCase):
    def test_elige_las_mismas_cuentas_que_apply_y_save_con_pr(self) -> None:
        for remoto in ("git@github-acme-dev:AcmeOrg/app.git", "https://github.com/acme/app.git",
                       "ssh://git@github.com/acme/app", "git@gitlab.com:acme/app.git",
                       "git@github.com:$(rm -rf ~)/app.git", "git@github-acme:acme/app.git"):
            with self.subTest(remoto=remoto):
                self.assertEqual(select_github_account.candidatas(remoto), propuesta.cuentas_candidatas(remoto))


class CuentaTest(unittest.TestCase):
    def cuenta(self, remoto: str | None, cuentas: set[str]) -> str | None:
        with mock.patch.object(select_github_account.shutil, "which", return_value="gh"), \
                mock.patch.object(select_github_account.subprocess, "run", side_effect=maquina(remoto, cuentas)):
            return select_github_account.cuenta("/repo")

    def test_elige_la_cuenta_del_alias_ssh(self) -> None:
        self.assertEqual("acme-dev", self.cuenta("git@github-acme-dev:AcmeOrg/app.git", {"acme-dev", "otra"}))

    def test_sin_el_alias_en_gh_usa_el_dueno(self) -> None:
        self.assertEqual("AcmeOrg", self.cuenta("git@github-acme-dev:AcmeOrg/app.git", {"AcmeOrg"}))

    def test_sin_ninguna_cuenta_iniciada_calla(self) -> None:
        self.assertIsNone(self.cuenta("git@github.com:acme/app.git", {"otra"}))

    def test_fuera_de_un_repositorio_calla(self) -> None:
        self.assertIsNone(self.cuenta(None, {"acme"}))

    def test_sin_gh_instalado_calla(self) -> None:
        with mock.patch.object(select_github_account.shutil, "which", return_value=None):
            self.assertIsNone(select_github_account.cuenta("/repo"))


class MainTest(unittest.TestCase):
    def correr(self, entorno: dict[str, str], cuenta: str | None) -> str:
        salida = io.StringIO()
        with mock.patch.dict(os.environ, entorno, clear=True), \
                mock.patch.object(select_github_account, "cuenta", return_value=cuenta), \
                mock.patch.object(sys, "stdin", io.StringIO(json.dumps({"cwd": "/repo"}))), \
                redirect_stdout(salida):
            self.assertEqual(0, select_github_account.main())
        return salida.getvalue()

    def test_escribe_la_orden_y_no_el_token(self) -> None:
        with tempfile.TemporaryDirectory() as carpeta:
            archivo = Path(carpeta) / "env"
            salida = self.correr({"CLAUDE_ENV_FILE": str(archivo)}, "acme-dev")

            self.assertEqual('export GH_TOKEN="$(gh auth token -u acme-dev)"\n',
                             archivo.read_text(encoding="utf-8"))
        contexto = json.loads(salida)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("acme-dev", contexto)
        self.assertIn("--watch", contexto)

    def test_respeta_un_gh_token_ya_definido(self) -> None:
        with tempfile.TemporaryDirectory() as carpeta:
            archivo = Path(carpeta) / "env"
            salida = self.correr({"CLAUDE_ENV_FILE": str(archivo), "GH_TOKEN": "propio"}, "acme-dev")

            self.assertFalse(archivo.exists())
        self.assertEqual("", salida)

    def test_sin_archivo_de_entorno_calla(self) -> None:
        self.assertEqual("", self.correr({}, "acme-dev"))

    def test_sin_cuenta_no_escribe_nada(self) -> None:
        with tempfile.TemporaryDirectory() as carpeta:
            archivo = Path(carpeta) / "env"
            salida = self.correr({"CLAUDE_ENV_FILE": str(archivo)}, None)

            self.assertFalse(archivo.exists())
        self.assertEqual("", salida)


if __name__ == "__main__":
    unittest.main()
