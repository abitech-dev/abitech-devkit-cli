import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from abitech_devkit import git

VERIFICADOR = Path(tempfile.mkdtemp()) / "check_commit_message.py"
VERIFICADOR.write_text("print()\n", encoding="utf-8")
VERIFICADOR_DEL_PACK = (Path(__file__).resolve().parents[1]
                        / "packages/pack/src/abitech_devkit_pack/global/hooks/check_commit_message.py")


def repositorio() -> Path:
    raiz = Path(tempfile.mkdtemp())
    subprocess.run(["git", "init", "-q"], cwd=raiz, check=True)
    return raiz


class RutasDeWslTest(unittest.TestCase):
    def test_reconoce_un_proyecto_de_wsl(self) -> None:
        self.assertTrue(git.es_de_wsl(Path("//wsl.localhost/Ubuntu/home/persona/projects/demo")))
        self.assertFalse(git.es_de_wsl(Path("C:/dev/demo")))

    def test_traduce_la_ruta_de_windows(self) -> None:
        self.assertEqual("/mnt/c/dev/x/hook.py", git.ruta_en_wsl(Path("C:/dev/x/hook.py")))

    def test_git_de_wsl_no_pasa_por_el_shell(self) -> None:
        repositorio_de_wsl = Path("//wsl.localhost/Ubuntu/home/persona/projects/demo")
        with mock.patch.object(git.subprocess, "run") as correr:
            git.git_en(repositorio_de_wsl, "for-each-ref", "--format=%(refname)")

        self.assertEqual(["wsl.exe", "-d", "Ubuntu", "--exec", "git", "-C", "/home/persona/projects/demo",
                          "for-each-ref", "--format=%(refname)"], correr.call_args.args[0])


class HookCommitMsgTest(unittest.TestCase):
    def hook(self, raiz: Path) -> Path:
        return raiz / ".git" / "hooks" / "commit-msg"

    def commit(self, raiz: Path, mensaje: str) -> int:
        comando = ["git", "-c", "user.name=Prueba", "-c", "user.email=prueba@ejemplo.pe",
                   "commit", "-q", "--allow-empty", "-m", mensaje]
        return subprocess.run(comando, cwd=raiz, capture_output=True, check=False).returncode

    def test_instala_el_hook_que_llama_al_verificador(self) -> None:
        raiz = repositorio()

        self.assertEqual("instalado", git.instalar_commit_msg(raiz, VERIFICADOR))
        texto = self.hook(raiz).read_bytes().decode("utf-8")
        self.assertIn(git.MARCA_DEL_HOOK, texto)
        self.assertIn('" --archivo "$1"', texto)
        self.assertNotIn("\r\n", texto)

    @unittest.skipIf(os.name == "nt", "Windows no tiene bit de ejecución")
    def test_el_hook_queda_ejecutable(self) -> None:
        raiz = repositorio()
        git.instalar_commit_msg(raiz, VERIFICADOR)

        self.assertTrue(os.access(self.hook(raiz), os.X_OK))

    def test_git_corre_el_hook_en_cada_commit(self) -> None:
        raiz = repositorio()
        git.instalar_commit_msg(raiz, VERIFICADOR_DEL_PACK)

        self.assertNotEqual(0, self.commit(raiz, "arreglos varios."))
        self.assertEqual(0, self.commit(raiz, "feat(citas): anotar la fecha del centro"))

    def test_el_hook_no_depende_de_donde_esta_instalado_devkit(self) -> None:
        raiz, entorno = repositorio(), Path(tempfile.mkdtemp()) / "lib/python3.14/site-packages"
        entorno.mkdir(parents=True)
        verificador = entorno / VERIFICADOR_DEL_PACK.name
        verificador.write_bytes(VERIFICADOR_DEL_PACK.read_bytes())
        git.instalar_commit_msg(raiz, verificador)

        verificador.unlink()

        self.assertNotEqual(0, self.commit(raiz, "arreglos varios."))
        self.assertEqual(0, self.commit(raiz, "feat(citas): anotar la fecha del centro"))

    def test_un_verificador_nuevo_cambia_la_copia(self) -> None:
        raiz = repositorio()
        git.instalar_commit_msg(raiz, VERIFICADOR)
        nuevo = Path(tempfile.mkdtemp()) / VERIFICADOR.name
        nuevo.write_text("print('nuevo')\n", encoding="utf-8")

        self.assertEqual("instalado", git.instalar_commit_msg(raiz, nuevo))

    def test_reinstalar_no_cambia_nada(self) -> None:
        raiz = repositorio()
        git.instalar_commit_msg(raiz, VERIFICADOR)

        self.assertEqual("al día", git.instalar_commit_msg(raiz, VERIFICADOR))

    def test_no_pisa_un_hook_propio_del_proyecto(self) -> None:
        raiz = repositorio()
        self.hook(raiz).write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")

        self.assertEqual("omitido: el proyecto ya tiene commit-msg", git.instalar_commit_msg(raiz, VERIFICADOR))
        self.assertEqual("#!/bin/sh\nexit 0\n", self.hook(raiz).read_text(encoding="utf-8"))

    def test_respeta_core_hookspath(self) -> None:
        raiz = repositorio()
        subprocess.run(["git", "config", "core.hooksPath", ".husky"], cwd=raiz, check=True)

        self.assertEqual("omitido: usa core.hooksPath", git.instalar_commit_msg(raiz, VERIFICADOR))
        self.assertFalse(self.hook(raiz).exists())


class IgnoradosTest(unittest.TestCase):
    def test_lista_lo_que_gitignore_deja_fuera(self) -> None:
        raiz = repositorio()
        (raiz / ".gitignore").write_text(".claude/*\n!.claude/rules/\n", encoding="utf-8")
        for relativa in (".claude/rules/core/00.md", ".claude/settings.json", ".claude/hooks/check.py"):
            (raiz / relativa).parent.mkdir(parents=True, exist_ok=True)
            (raiz / relativa).write_text("x", encoding="utf-8")

        fuera = git.ignorados(raiz, [".claude/rules/core/00.md", ".claude/settings.json", ".claude/hooks/check.py"])

        self.assertEqual([".claude/hooks/check.py", ".claude/settings.json"], sorted(fuera))


def git_en(carpeta: Path, *argumentos: str) -> None:
    autor = ["-c", "user.name=Prueba", "-c", "user.email=prueba@ejemplo.pe"]
    subprocess.run(["git", *autor, *argumentos], cwd=carpeta, capture_output=True, check=True)


class AtrasoTest(unittest.TestCase):
    def setUp(self) -> None:
        base = Path(tempfile.mkdtemp())
        self.origen = base / "origen.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.origen)], check=True)
        self.local, self.ajeno = base / "local", base / "ajeno"
        for clon in (self.local, self.ajeno):
            subprocess.run(["git", "clone", "-q", str(self.origen), str(clon)], capture_output=True, check=True)
        git_en(self.local, "commit", "-q", "--allow-empty", "-m", "inicio")
        git_en(self.local, "push", "-q", "origin", "HEAD:main")
        git_en(self.ajeno, "pull", "-q", "origin", "main")

    def test_al_dia_no_esta_atrasado(self) -> None:
        self.assertFalse(git.esta_atrasado(self.local))

    def test_un_commit_nuevo_en_origin_lo_atrasa(self) -> None:
        git_en(self.ajeno, "commit", "-q", "--allow-empty", "-m", "regla nueva")
        git_en(self.ajeno, "push", "-q", "origin", "HEAD:main")

        self.assertTrue(git.esta_atrasado(self.local))

    def test_tras_traerlo_queda_al_dia(self) -> None:
        git_en(self.ajeno, "commit", "-q", "--allow-empty", "-m", "regla nueva")
        git_en(self.ajeno, "push", "-q", "origin", "HEAD:main")

        git_en(self.local, "pull", "-q", "origin", "main")

        self.assertFalse(git.esta_atrasado(self.local))

    def test_un_commit_propio_sin_subir_no_lo_atrasa(self) -> None:
        git_en(self.local, "commit", "-q", "--allow-empty", "-m", "en curso")

        self.assertFalse(git.esta_atrasado(self.local))

    def test_sin_remoto_no_se_sabe(self) -> None:
        self.assertIsNone(git.esta_atrasado(repositorio()))


if __name__ == "__main__":
    unittest.main()
