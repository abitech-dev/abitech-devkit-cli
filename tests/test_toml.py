import io
import tempfile
import tomllib
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from abitech_devkit import biblioteca, cli, config, maquina
from abitech_devkit.errores import DevkitError

GLOBAL = {"destino": "~/.claude", "rutas": ["rules/core", "hooks"], "agentes": ["claude"]}
PROPIO = {"modo": "compartido", "extends": ["laravel-package"],
          "practicas": ["branching/github-flow", "release/merge-to-main", "environments/local-prod"],
          "muestras": ["src/PaymentManager.php"]}
AJENO = {"modo": "privado", "mas": ["octane"]}


class EscritorTomlTest(unittest.TestCase):
    def test_lo_escrito_se_lee_igual(self) -> None:
        datos = {"version": 1, "activo": True, "nombre": "Perú \"central\"",
                 "global": {"rutas": ["rules/core", "skills/x"], "vacia": []},
                 "proyectos": {"demo": {"modo": "privado", "biblioteca": {"tech/laravel.md": "abc"}},
                               "otro.raro": {}}}

        self.assertEqual(datos, tomllib.loads(config.a_toml(datos)))

    def test_cada_proyecto_es_una_tabla(self) -> None:
        texto = config.a_toml({"proyectos": {"demo": {"modo": "privado"}}})

        self.assertIn('[proyectos.demo]\nmodo = "privado"\n', texto)
        self.assertNotIn("[proyectos]\n", texto)

    def test_una_lista_larga_va_un_elemento_por_linea(self) -> None:
        texto = config.a_toml({"muestras": [f"app/Servicios/Archivo{n}.php" for n in range(4)]})

        self.assertIn('muestras = [\n    "app/Servicios/Archivo0.php",\n', texto)


class Repositorios(unittest.TestCase):
    """Un central con una organización, cada uno con su `devkit.toml` y su `devkit.lock`."""

    def setUp(self) -> None:
        carpeta = Path(tempfile.mkdtemp())
        self.central, self.organizacion = carpeta / "central", carpeta / "acme-devkit-config"
        (self.central / "global").mkdir(parents=True)
        config.escribir_toml(self.central / "devkit.toml", {
            "global": GLOBAL, "organizaciones": {"acme": "../acme-devkit-config"},
            "proyectos": {"propio": PROPIO}}, "# Central")
        config.escribir_toml(self.organizacion / "devkit.toml", {"proyectos": {"ajeno": AJENO}}, "# Acme")
        config.escribir_toml(self.organizacion / "devkit.lock", {
            "version": 1, "proyectos": {"ajeno": {"biblioteca": {"tech/octane.md": "b2"}}}}, "# Bloqueo")

    def cargar(self) -> dict:
        return config.cargar(self.central)


class CargaTest(Repositorios):
    def test_suma_los_proyectos_de_cada_organizacion(self) -> None:
        self.assertEqual({"ajeno": AJENO, "propio": PROPIO}, self.cargar()["projects"])

    def test_un_central_con_devkit_toml_se_reconoce(self) -> None:
        self.assertTrue(maquina.es_central(self.central))

    def test_un_devkit_json_ya_no_se_lee_y_explica_como_convertirlo(self) -> None:
        for repositorio in (self.central, self.organizacion):
            with self.subTest(repositorio=repositorio.name):
                (repositorio / "devkit.toml").rename(repositorio / "devkit.json")

                with self.assertRaises(DevkitError) as error:
                    self.cargar()

                self.assertIn(f"{repositorio.resolve() / 'devkit.json'}", str(error.exception))
                self.assertIn("abitechdev-devkit==0.7.0 migrate", str(error.exception))
                (repositorio / "devkit.json").rename(repositorio / "devkit.toml")

    def test_migrate_ya_no_es_un_verbo(self) -> None:
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as salida:
            cli.construir_parser().parse_args(["migrate"])

        self.assertEqual(2, salida.exception.code)


class BloqueoTest(Repositorios):
    def test_lee_la_huella_del_bloqueo_de_la_organizacion(self) -> None:
        configuracion = self.cargar()

        self.assertEqual(self.organizacion.resolve() / "devkit.lock", biblioteca.ruta_del_bloqueo(configuracion, "ajeno"))
        self.assertEqual({"tech/octane.md": "b2"}, biblioteca.adoptado(configuracion, "ajeno"))

    def test_apply_escribe_la_huella_en_el_bloqueo_de_la_organizacion(self) -> None:
        configuracion = self.cargar()
        (self.central / "library/tech/backend").mkdir(parents=True)
        (self.central / "library/tech/backend/octane.md").write_text("octane", encoding="utf-8")

        biblioteca.escribir_bloqueo(configuracion, "ajeno")

        bloqueo = tomllib.loads((self.organizacion / "devkit.lock").read_text(encoding="utf-8"))
        self.assertEqual(["tech/octane.md"], list(bloqueo["proyectos"]["ajeno"]["biblioteca"]))
        self.assertTrue((self.organizacion / "devkit.lock").read_text(encoding="utf-8").startswith("#"))


if __name__ == "__main__":
    unittest.main()
