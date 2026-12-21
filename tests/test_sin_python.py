"""Los hooks en una máquina con `python3` y sin `python`, como macOS."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from abitech_devkit import git

VERIFICADOR_DEL_PACK = (Path(__file__).resolve().parents[1]
                        / "packages/pack/src/abitech_devkit_pack/global/hooks/check_commit_message.py")
COMMIT_MAL = "git commit -m 'arreglos varios.'"
COMMIT_BIEN = "git commit -m 'feat(citas): anotar la fecha del centro'"


def envolver(carpeta: Path, nombre: str, programa: str) -> None:
    """Un ejecutable `nombre` en `carpeta` que llama a `programa`."""
    ruta = carpeta / nombre
    ruta.write_text(f'#!/bin/sh\nexec "{programa}" "$@"\n', encoding="utf-8")
    ruta.chmod(0o755)


def programa(nombre: str) -> str:
    ruta = shutil.which(nombre)
    if ruta is None:
        raise unittest.SkipTest(f"falta {nombre} en el PATH")
    return ruta


@unittest.skipIf(os.name == "nt", "Windows usa `python`")
class HooksSinPythonTest(unittest.TestCase):
    """Sin mocks: `apply global` y cada hook corren con un PATH sin `python`."""

    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp()).resolve()
        binarios = self.raiz / "bin"
        binarios.mkdir()
        envolver(binarios, "python3", sys.executable)
        for nombre in ("git", "dirname"):
            envolver(binarios, nombre, programa(nombre))
        self.home = self.raiz / "home"
        self.home.mkdir()
        self.entorno = {"PATH": str(binarios), "HOME": str(self.home),
                        "XDG_CONFIG_HOME": str(self.raiz / "config"), "LANG": "C.UTF-8"}
        self.assertIsNone(shutil.which("python", path=self.entorno["PATH"]))

    def correr(self, comando: list[str], entrada: dict[str, object] | None = None,
               carpeta: Path | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(comando, input=json.dumps(entrada or {}), cwd=carpeta or self.raiz,
                              env=self.entorno, capture_output=True, text=True, encoding="utf-8", check=False)

    def aplicar_global(self) -> list[dict[str, Any]]:
        central = self.raiz / "central"
        central.mkdir()
        destino = (self.home / ".claude").as_posix()
        (central / "devkit.toml").write_text(
            f'paquetes = ["estandar"]\n\n[global]\ndestino = "{destino}"\nrutas = ["hooks"]\n'
            'claves_de_ajustes = ["hooks"]\n', encoding="utf-8")
        devkit = ["python3", "-m", "abitech_devkit", "--central", str(central)]
        aplicado = self.correr([*devkit, "apply", "global", "--si"])
        self.assertEqual(0, aplicado.returncode, aplicado.stdout + aplicado.stderr)
        ajustes = json.loads((self.home / ".claude/settings.json").read_text(encoding="utf-8"))
        return [hook for grupos in ajustes["hooks"].values() for grupo in grupos for hook in grupo["hooks"]]

    def hook(self, hooks: list[dict[str, Any]], script: str) -> list[str]:
        elegido = next(h for h in hooks if h["args"][0].endswith(script))
        return [elegido["command"], *elegido["args"]]

    def test_apply_global_registra_cada_hook_con_python3(self) -> None:
        hooks = self.aplicar_global()

        self.assertEqual(len(list(VERIFICADOR_DEL_PACK.parent.glob("*.py"))), len(hooks))
        self.assertEqual({"python3"}, {hook["command"] for hook in hooks})

    def test_cada_hook_registrado_corre_con_python3(self) -> None:
        hooks = self.aplicar_global()
        editado = self.raiz / "editado.py"
        editado.write_text("# Cuenta los días hábiles.\nx = 1\n", encoding="utf-8")
        escritura = {"tool_name": "Write", "tool_input": {"file_path": str(editado)}}

        def salida(script: str, entrada: dict[str, object]) -> int:
            return self.correr(self.hook(hooks, script), entrada).returncode

        self.assertEqual(2, salida("check_commit_message.py", {"tool_input": {"command": COMMIT_MAL}}))
        self.assertEqual(0, salida("check_commit_message.py", {"tool_input": {"command": COMMIT_BIEN}}))
        self.assertEqual(0, salida("check_comments.py", escritura))
        self.assertEqual(0, salida("format_edited_file.py", escritura))
        self.assertEqual(0, salida("check_config_drift.py", {"cwd": str(self.raiz)}))
        self.assertEqual(0, salida("select_github_account.py", {"cwd": str(self.raiz)}))

    def test_el_hook_commit_msg_de_git_usa_python3(self) -> None:
        proyecto = self.raiz / "proyecto"
        proyecto.mkdir()
        self.correr(["git", "init", "-q"], carpeta=proyecto)
        git.instalar_commit_msg(proyecto, VERIFICADOR_DEL_PACK)
        autor = ["git", "-c", "user.name=Prueba", "-c", "user.email=prueba@ejemplo.pe", "commit", "-q", "--allow-empty"]

        rechazado = self.correr([*autor, "-m", "arreglos varios."], carpeta=proyecto)
        aceptado = self.correr([*autor, "-m", "feat(citas): anotar la fecha del centro"], carpeta=proyecto)

        self.assertNotEqual(0, rechazado.returncode)
        self.assertNotIn("falta Python", rechazado.stderr)
        self.assertEqual(0, aceptado.returncode, aceptado.stderr)


if __name__ == "__main__":
    unittest.main()
