import sys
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


if __name__ == "__main__":
    unittest.main()
