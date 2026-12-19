import unittest

import abitech_devkit_pack
from abitech_devkit_pack import revision

FRONTMATTER = '---\npaths:\n  - "' + "a" * 90 + '/**"\n---\n\n'


class HistorialTest(unittest.TestCase):
    def test_un_ticket_o_una_fecha_es_historial(self) -> None:
        avisos = revision.revisar_regla("rules/core/00.md", "# Conducta\n\nDesde SCRUM-12 y el 2026-01-05.\n")

        self.assertEqual(2, len(avisos))
        self.assertIn("«SCRUM-12» es historial", avisos[0])

    def test_una_regla_vigente_no_avisa(self) -> None:
        self.assertEqual([], revision.revisar_regla("rules/core/00.md", "# Conducta\n\nDIRECTIVA: directa.\n"))


class MayusculasTest(unittest.TestCase):
    def test_un_titulo_gritado_lo_avisa(self) -> None:
        avisos = revision.revisar_regla("rules/tech/x.md", "# X\n\n1. **NUNCA HAGAS ESTO.** Motivo.\n")

        self.assertEqual(["título en mayúsculas «NUNCA HAGAS ESTO.»"], avisos)

    def test_una_sigla_no_es_un_titulo_gritado(self) -> None:
        self.assertEqual([], revision.revisar_regla("rules/tech/x.md", "# X\n\n1. **CQS y DDD.** Motivo.\n"))


class LineaLargaTest(unittest.TestCase):
    def test_una_linea_de_prosa_de_mas_de_80_caracteres_en_una_regla_propia_es_aviso(self) -> None:
        texto = FRONTMATTER + "# Dominio\n\n1. **Larga.** " + "palabra " * 12 + "\n"

        avisos = revision.revisar_regla("rules/project/domain.md", texto)

        self.assertEqual(1, len(avisos))
        self.assertIn("80", avisos[0])

    def test_tablas_codigo_y_frontmatter_no_cuentan(self) -> None:
        texto = FRONTMATTER + "# Dominio\n\n| " + "celda " * 20 + "|\n\n```bash\n" + "comando " * 15 + "\n```\n"

        self.assertEqual([], revision.revisar_regla("rules/project/domain.md", texto))

    def test_una_regla_de_la_base_no_mide_el_ancho(self) -> None:
        texto = "# Base\n\n" + "palabra " * 12 + "\n"

        self.assertEqual([], revision.revisar_regla("rules/core/00.md", texto))


class ContratoTest(unittest.TestCase):
    def test_el_pack_expone_la_revision(self) -> None:
        self.assertIs(revision.revisar_regla, abitech_devkit_pack.revisar_regla)


if __name__ == "__main__":
    unittest.main()
