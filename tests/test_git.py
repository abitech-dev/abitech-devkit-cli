import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from abitech_devkit import git  # noqa: E402

VERIFICADOR = Path("C:/dev/central/global/hooks/check_commit_message.py")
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


class HookCommitMsgTest(unittest.TestCase):
    def hook(self, raiz: Path) -> Path:
        return raiz / ".git" / "hooks" / "commit-msg"

    def test_instala_el_hook_que_llama_al_verificador(self) -> None:
        raiz = repositorio()

        self.assertEqual("instalado", git.instalar_commit_msg(raiz, VERIFICADOR))
        texto = self.hook(raiz).read_bytes().decode("utf-8")
        self.assertIn(git.MARCA_DEL_HOOK, texto)
        self.assertIn('check_commit_message.py" --archivo', texto)
        self.assertNotIn("\r\n", texto)

    @unittest.skipIf(os.name == "nt", "Windows no tiene bit de ejecución")
    def test_el_hook_queda_ejecutable(self) -> None:
        raiz = repositorio()
        git.instalar_commit_msg(raiz, VERIFICADOR)

        self.assertTrue(os.access(self.hook(raiz), os.X_OK))

    def test_git_corre_el_hook_en_cada_commit(self) -> None:
        raiz = repositorio()
        git.instalar_commit_msg(raiz, VERIFICADOR_DEL_PACK)

        def commit(mensaje: str) -> int:
            comando = ["git", "-c", "user.name=Prueba", "-c", "user.email=prueba@ejemplo.pe",
                       "commit", "-q", "--allow-empty", "-m", mensaje]
            return subprocess.run(comando, cwd=raiz, capture_output=True).returncode

        self.assertNotEqual(0, commit("arreglos varios."))
        self.assertEqual(0, commit("feat(citas): anotar la fecha del centro"))

    def test_reinstalar_no_cambia_nada(self) -> None:
        raiz = repositorio()
        git.instalar_commit_msg(raiz, VERIFICADOR)

        self.assertEqual("al día", git.instalar_commit_msg(raiz, VERIFICADOR))

    def test_no_pisa_un_hook_propio_del_proyecto(self) -> None:
        raiz = repositorio()
        self.hook(raiz).write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")

        self.assertEqual("omitido: el proyecto ya tiene commit-msg", git.instalar_commit_msg(raiz, VERIFICADOR))
        self.assertEqual("#!/bin/sh\nexit 0\n", self.hook(raiz).read_text(encoding="utf-8"))

    def test_actualiza_el_hook_que_instalo_la_version_anterior(self) -> None:
        raiz = repositorio()
        self.hook(raiz).write_text(f"#!/bin/sh\n{git.MARCAS_ANTERIORES[0]}\nexec python viejo.py\n", encoding="utf-8")

        self.assertEqual("instalado", git.instalar_commit_msg(raiz, VERIFICADOR))
        self.assertIn(git.MARCA_DEL_HOOK, self.hook(raiz).read_text(encoding="utf-8"))

    def test_respeta_core_hookspath(self) -> None:
        raiz = repositorio()
        subprocess.run(["git", "config", "core.hooksPath", ".husky"], cwd=raiz, check=True)

        self.assertEqual("omitido: usa core.hooksPath", git.instalar_commit_msg(raiz, VERIFICADOR))
        self.assertFalse(self.hook(raiz).exists())


if __name__ == "__main__":
    unittest.main()


class IgnoradosTest(unittest.TestCase):
    def test_lista_lo_que_gitignore_deja_fuera(self) -> None:
        raiz = repositorio()
        (raiz / ".gitignore").write_text(".claude/*\n!.claude/rules/\n", encoding="utf-8")
        for relativa in (".claude/rules/core/00.md", ".claude/settings.json", ".claude/hooks/check.py"):
            (raiz / relativa).parent.mkdir(parents=True, exist_ok=True)
            (raiz / relativa).write_text("x", encoding="utf-8")

        fuera = git.ignorados(raiz, [".claude/rules/core/00.md", ".claude/settings.json", ".claude/hooks/check.py"])

        self.assertEqual([".claude/hooks/check.py", ".claude/settings.json"], sorted(fuera))
