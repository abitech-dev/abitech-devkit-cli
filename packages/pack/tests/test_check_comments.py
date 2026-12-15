import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack/global/hooks"))
import check_comments  # noqa: E402

ESTILO_CSS = [
    "<style>",
    "    :root {",
    "        --fondo: #f8fafc;",
    "        --superficie: #ffffff;",
    "        --borde: #e2e8f0;",
    "        --texto: #0f172a;",
    "    }",
    "</style>",
]


class BloquesDeComentariosTest(unittest.TestCase):
    def avisos(self, nombre: str, lineas: list[str]) -> list[tuple[int, str]]:
        marcas = check_comments.marcas_de(Path(nombre).suffix, nombre)
        return check_comments.buscar_bloques(lineas, set(range(1, len(lineas) + 1)), marcas)

    def test_las_variables_css_de_un_html_no_son_comentarios(self) -> None:
        self.assertEqual([], self.avisos("offline.html", ESTILO_CSS))

    def test_las_variables_css_de_un_vue_no_son_comentarios(self) -> None:
        self.assertEqual([], self.avisos("Pantalla.vue", ESTILO_CSS))

    def test_en_sql_los_guiones_siguen_siendo_comentarios(self) -> None:
        lineas = ["-- Uno.", "-- Dos.", "-- Tres.", "SELECT 1;"]

        self.assertEqual(1, len(self.avisos("consulta.sql", lineas)))

    def test_en_typescript_tres_comentarios_seguidos_son_un_bloque(self) -> None:
        lineas = ["// Uno.", "// Dos.", "// Tres.", "const a = 1;"]

        self.assertEqual(1, len(self.avisos("modulo.ts", lineas)))


class MotivoDeLineaTest(unittest.TestCase):
    def motivo(self, nombre: str, linea: str) -> str | None:
        marcas = check_comments.marcas_de(Path(nombre).suffix, nombre)
        texto = check_comments.texto_de_comentario(linea, marcas)
        return check_comments.motivo_de_linea(linea, texto or "", "", marcas, [])

    def test_el_todo_con_referencia_admite_los_dos_puntos(self) -> None:
        self.assertIsNone(self.motivo("a.py", "# TODO(TICKET-123): validar el RUC."))

    def test_las_directivas_de_herramientas_no_son_prosa(self) -> None:
        directivas = [
            ("a.py", "# -*- coding: utf-8 -*-"),
            ("a.py", "# type: ignore[import]"),
            ("a.py", "# pylint: disable=too-many-locals"),
            ("a.yml", "# yaml-language-server: $schema=./esquema.json"),
            ("a.ts", "// @ts-expect-error: la librería no trae tipos."),
            ("a.ts", "// eslint-disable-next-line no-console"),
        ]
        for nombre, linea in directivas:
            self.assertIsNone(self.motivo(nombre, linea), linea)

    def test_una_muletilla_se_busca_como_palabra_entera(self) -> None:
        self.assertIsNone(self.motivo("a.py", "# Un RUC escrito incorrectamente se rechaza."))
        self.assertEqual("muletilla «simplemente»", self.motivo("a.py", "# Simplemente se rechaza."))


class SelectorUniversalCssTest(unittest.TestCase):
    def test_el_asterisco_fuera_de_un_bloque_no_abre_comentario(self) -> None:
        archivo = Path(tempfile.mkdtemp()) / "estilos.css"
        archivo.write_text("* {\n  margin: 0;\n}\n* > p:hover { color: red; }\n", encoding="utf-8")

        self.assertEqual([], check_comments.avisos_de(archivo, {1, 2, 3, 4}, []))

    def test_el_asterisco_dentro_de_un_bloque_sigue_siendo_comentario(self) -> None:
        archivo = Path(tempfile.mkdtemp()) / "estilos.css"
        archivo.write_text("/*\n * Simplemente el reinicio.\n */\n", encoding="utf-8")

        self.assertEqual([(2, "muletilla «simplemente»")], check_comments.avisos_de(archivo, {1, 2, 3}, []))


if __name__ == "__main__":
    unittest.main()
