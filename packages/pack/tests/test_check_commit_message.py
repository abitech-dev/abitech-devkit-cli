import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack/global/hooks"))
import check_commit_message  # noqa: E402

ASUNTO = "feat(citas): anotar la fecha que da el centro"


class CuerpoDelCommitTest(unittest.TestCase):
    def test_sin_cuerpo_pasa(self) -> None:
        self.assertEqual([], check_commit_message.revisar(ASUNTO))

    def test_dos_lineas_con_el_porque_pasan(self) -> None:
        mensaje = f"{ASUNTO}\n\nLa fecha la fija el centro según cupos.\nLa de la norma solo aproxima."

        self.assertEqual([], check_commit_message.revisar(mensaje))

    def test_tres_lineas_se_rechazan_porque_cuentan_el_diff(self) -> None:
        mensaje = f"{ASUNTO}\n\nUna línea.\nOtra línea.\nY una tercera."

        self.assertIn("el cuerpo tiene 3 líneas y el tope es 2", check_commit_message.revisar(mensaje))

    def test_los_pies_no_cuentan_como_cuerpo(self) -> None:
        mensaje = f"{ASUNTO}\n\nEl motivo en una línea.\n\nRefs #12\nBREAKING CHANGE: cambia la ruta"

        self.assertEqual([], check_commit_message.revisar(mensaje))


class MensajeDeGitTest(unittest.TestCase):
    """El hook commit-msg de git lee el mensaje de un archivo."""

    def escribir(self, texto: str) -> str:
        ruta = Path(tempfile.mkdtemp()) / "COMMIT_EDITMSG"
        ruta.write_text(texto, encoding="utf-8")
        return str(ruta)

    def test_quita_los_comentarios_y_lo_que_sigue_a_la_tijera(self) -> None:
        texto = f"{ASUNTO}\n# Comentario de git\n# ------------------------ >8 ------------------------\ndiff --git a b\n"

        self.assertEqual(ASUNTO, check_commit_message.mensaje_de_git(texto))

    def test_un_mensaje_valido_pasa(self) -> None:
        self.assertEqual(0, check_commit_message.revisar_archivo(self.escribir(f"{ASUNTO}\n")))

    def test_un_mensaje_invalido_detiene_el_commit(self) -> None:
        self.assertEqual(1, check_commit_message.revisar_archivo(self.escribir("arreglos varios.\n")))

    def test_los_mensajes_que_escribe_git_pasan(self) -> None:
        for texto in ("Merge branch 'main' into feat/x\n", 'Revert "feat: algo"\n', "fixup! feat(x): algo\n"):
            self.assertEqual(0, check_commit_message.revisar_archivo(self.escribir(texto)), texto)


if __name__ == "__main__":
    unittest.main()
