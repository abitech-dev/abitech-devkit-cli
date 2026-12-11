import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src/abitech_devkit_pack/global/skills/preparing-repositories/scripts"))
import check_readme  # noqa: E402

BUENO = """# Nodo SSH API

Accesos a servidores por equipo, terminal en el navegador y auditoría.

![Pantalla de servidores](docs/imagenes/servidores.png)

## Inicio rápido

```bash
sh deploy/docker/desplegar.sh
```

Más en [desarrollo](docs/desarrollo.md).

## Licencia

Propietaria. Copyright (c) 2026 ABItech Perú.
"""


class RevisarReadmeTest(unittest.TestCase):
    def revisar(self, texto: str) -> list[str]:
        raiz = Path(tempfile.mkdtemp())
        (raiz / "docs/imagenes").mkdir(parents=True)
        (raiz / "docs/imagenes/servidores.png").write_bytes(b"png")
        (raiz / "docs/desarrollo.md").write_text("# Desarrollo\n", encoding="utf-8")
        readme = raiz / "README.md"
        readme.write_text(texto, encoding="utf-8")
        return check_readme.revisar(readme)

    def test_un_readme_correcto_no_da_errores(self) -> None:
        self.assertEqual([], self.revisar(BUENO))

    def test_emoji_en_un_titulo(self) -> None:
        errores = self.revisar(BUENO.replace("## Inicio rápido", "## 🚀 Inicio rápido"))

        self.assertTrue(any("emoji" in e for e in errores), errores)

    def test_descripcion_de_mas_de_120_caracteres(self) -> None:
        errores = self.revisar(BUENO.replace("Accesos a servidores", "x" * 120 + " accesos"))

        self.assertTrue(any("120" in e for e in errores), errores)

    def test_la_descripcion_cuenta_el_parrafo_entero(self) -> None:
        errores = self.revisar(BUENO.replace("terminal en el navegador y auditoría.",
                                             "terminal en el navegador" + chr(10) + "y auditoría con "
                                             + "x" * 60 + "."))

        self.assertTrue(any("120" in e for e in errores), errores)

    def test_encabezado_centrado_con_logo(self) -> None:
        cabecera = ('<p align="center">' + chr(10) + '  <img alt="Nodo SSH" src="docs/imagenes/servidores.png" height="72">'
                    + chr(10) + "</p>" + chr(10) + '<h1 align="center">Nodo SSH API</h1>' + chr(10)
                    + '<p align="center">Controla el acceso de cada equipo a sus servidores.</p>' + chr(10))
        texto = BUENO.replace("# Nodo SSH API" + chr(10) + chr(10)
                              + "Accesos a servidores por equipo, terminal en el navegador y auditoría." + chr(10), cabecera)

        self.assertEqual([], self.revisar(texto))

    def test_dos_puntos_como_conector(self) -> None:
        errores = self.revisar(BUENO.replace("Accesos a servidores por equipo", "Nodo SSH: accesos a servidores")
                               .replace("Más en", "- Organizaciones y equipos: un espacio por persona." + chr(10) + chr(10) + "Más en"))

        self.assertEqual(2, sum("dos puntos" in e for e in errores), errores)

    def test_dos_puntos_en_hora_url_o_codigo_no_cuentan(self) -> None:
        texto = BUENO.replace("Más en", "A las 09:15 abre `uso: x` en http://localhost:8000. Más en")

        self.assertEqual([], self.revisar(texto))

    def test_coloquialismo(self) -> None:
        errores = self.revisar(BUENO.replace("Más en", "No hace falta instalar nada. Más en"))

        self.assertTrue(any("no hace falta" in e.lower() for e in errores), errores)

    def test_frase_de_relleno(self) -> None:
        errores = self.revisar(BUENO.replace("Más en", "Bienvenido. Más en"))

        self.assertTrue(any("Bienvenido" in e for e in errores), errores)

    def test_separador_entre_secciones(self) -> None:
        errores = self.revisar(BUENO.replace("## Licencia", "---\n\n## Licencia"))

        self.assertTrue(any("---" in e for e in errores), errores)

    def test_imagen_sin_texto_alternativo_o_que_no_existe(self) -> None:
        errores = self.revisar(BUENO.replace("![Pantalla de servidores](docs/imagenes/servidores.png)",
                                             "![](docs/imagenes/falta.png)"))

        self.assertTrue(any("alt" in e for e in errores), errores)
        self.assertTrue(any("falta.png" in e for e in errores), errores)

    def test_enlace_relativo_roto(self) -> None:
        errores = self.revisar(BUENO.replace("docs/desarrollo.md", "docs/no-existe.md#uso"))

        self.assertTrue(any("no-existe.md" in e for e in errores), errores)

    def test_la_licencia_va_al_final(self) -> None:
        errores = self.revisar(BUENO + "\n## Contribuir\n\nPor PR.\n")

        self.assertTrue(any("Licencia" in e for e in errores), errores)

    def test_bloque_de_codigo_sin_lenguaje(self) -> None:
        errores = self.revisar(BUENO.replace("```bash", "```"))

        self.assertTrue(any("lenguaje" in e for e in errores), errores)

    def test_un_bloque_de_codigo_no_cuenta_como_titulo(self) -> None:
        texto = BUENO.replace("sh deploy/docker/desplegar.sh", "# comentario del script\nsh desplegar.sh")

        self.assertEqual([], self.revisar(texto))


if __name__ == "__main__":
    unittest.main()
