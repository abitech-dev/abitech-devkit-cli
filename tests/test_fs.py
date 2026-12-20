import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from abitech_devkit import fs


def escribir(ruta: Path, texto: str = "x") -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


class DiscoSimuladoTest(unittest.TestCase):
    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        escribir(self.raiz / "a.txt", "real")

    def test_lee_lo_que_escribio_sin_tocar_el_disco(self) -> None:
        with fs.simulado() as disco:
            fs.disco().escribir(self.raiz / "a.txt", b"nuevo")
            fs.disco().escribir(self.raiz / "sub/b.txt", b"b")
            leido = fs.disco().leer(self.raiz / "a.txt")
            listado = fs.archivos(self.raiz, ["sub"])

        self.assertEqual((b"nuevo", {"sub/b.txt"}), (leido, listado))
        self.assertEqual("real", (self.raiz / "a.txt").read_text(encoding="utf-8"))
        self.assertFalse((self.raiz / "sub").exists())
        self.assertEqual([("cambiar", self.raiz / "a.txt"), ("crear", self.raiz / "sub/b.txt")], disco.cambios())

    def test_lo_borrado_deja_de_existir_solo_en_la_simulacion(self) -> None:
        with fs.simulado() as disco:
            fs.disco().borrar(self.raiz / "a.txt")
            existe = fs.disco().existe(self.raiz / "a.txt")

        self.assertEqual((False, [("borrar", self.raiz / "a.txt")]), (existe, disco.cambios()))
        self.assertTrue((self.raiz / "a.txt").exists())

    def test_los_cambios_salen_en_el_mismo_orden_en_todo_sistema(self) -> None:
        nombres = ["skill/scripts/x.py", "skill/SKILL.md", "skill/references.md", "B.md", "a.md"]
        with fs.simulado() as disco:
            for nombre in nombres:
                fs.disco().escribir(self.raiz / nombre, b"x")

        relativas = [ruta.relative_to(self.raiz).as_posix() for _, ruta in disco.cambios()]
        self.assertEqual(["a.md", "B.md", "skill/references.md", "skill/scripts/x.py", "skill/SKILL.md"], relativas)

    def test_escribir_lo_mismo_o_cambiar_solo_el_fin_de_linea_no_es_cambio(self) -> None:
        (self.raiz / "crlf.txt").write_bytes(b"uno\r\ndos\r\n")
        with fs.simulado() as disco:
            fs.disco().escribir(self.raiz / "a.txt", b"real")
            fs.disco().escribir(self.raiz / "crlf.txt", b"uno\ndos\n")
            fs.disco().escribir(self.raiz / "temporal.txt", b"t")
            fs.disco().borrar(self.raiz / "temporal.txt")

        self.assertEqual([], disco.cambios())


class DiscoTest(unittest.TestCase):
    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        self.ajustes = self.raiz / "settings.json"
        escribir(self.ajustes, "previo")

    def test_si_el_disco_falla_al_escribir_queda_el_archivo_anterior(self) -> None:
        with mock.patch("os.fsync", side_effect=OSError("disco lleno")), self.assertRaises(OSError):
            fs.disco().escribir(self.ajustes, b"nuevo")

        self.assertEqual("previo", self.ajustes.read_text(encoding="utf-8"))
        self.assertEqual([self.ajustes], list(self.raiz.iterdir()))

    def test_si_el_disco_falla_al_copiar_queda_el_archivo_anterior(self) -> None:
        origen = self.raiz / "origen" / "settings.json"
        escribir(origen, "nuevo")

        with mock.patch("os.fsync", side_effect=OSError("disco lleno")), self.assertRaises(OSError):
            fs.disco().copiar(origen, self.ajustes)

        self.assertEqual("previo", self.ajustes.read_text(encoding="utf-8"))
        self.assertEqual({self.ajustes, origen.parent}, set(self.raiz.iterdir()))

    def test_escribir_y_copiar_no_dejan_temporales(self) -> None:
        origen = self.raiz / "origen.txt"
        escribir(origen, "copia")

        fs.disco().escribir(self.ajustes, b"nuevo")
        fs.disco().copiar(origen, self.raiz / "sub" / "copia.txt")

        self.assertEqual("nuevo", self.ajustes.read_text(encoding="utf-8"))
        self.assertEqual("copia", (self.raiz / "sub" / "copia.txt").read_text(encoding="utf-8"))
        self.assertEqual({self.ajustes, origen, self.raiz / "sub"}, set(self.raiz.iterdir()))
        self.assertEqual([self.raiz / "sub" / "copia.txt"], list((self.raiz / "sub").iterdir()))

    @unittest.skipIf(os.name == "nt", "Windows no tiene bits de permiso")
    def test_reescribir_conserva_los_permisos_del_archivo(self) -> None:
        self.ajustes.chmod(0o755)

        fs.disco().escribir(self.ajustes, b"nuevo")

        self.assertEqual(0o755, self.ajustes.stat().st_mode & 0o777)


if __name__ == "__main__":
    unittest.main()
