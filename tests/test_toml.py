import io
import json
import os
import tempfile
import tomllib
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from abitech_devkit import biblioteca, cli, config, maquina, migracion

GLOBAL = {"destino": "~/.claude", "rutas": ["rules/core", "hooks"], "agentes": ["claude"]}
PROPIO = {"modo": "compartido", "extends": ["laravel-package"],
          "practicas": ["branching/github-flow", "release/merge-to-main", "environments/local-prod"],
          "muestras": ["src/PaymentManager.php"]}
AJENO = {"modo": "privado", "mas": ["octane"]}


def escribir_json(ruta: Path, datos: dict) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")


def escribir(ruta: Path, texto: str) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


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
    """Un central con una organización, en JSON como hoy."""

    def setUp(self) -> None:
        carpeta = Path(tempfile.mkdtemp())
        self.central, self.organizacion = carpeta / "central", carpeta / "acme-devkit-config"
        (self.central / "global").mkdir(parents=True)
        escribir_json(self.central / "devkit.json", {
            "$schema": "./schemas/devkit.schema.json", "global": GLOBAL,
            "organizaciones": {"acme": "../acme-devkit-config"}, "projects": {"propio": PROPIO}})
        escribir_json(self.organizacion / "devkit.json", {"projects": {"ajeno": AJENO}})
        escribir_json(self.central / "projects/propio/devkit.lock.json", {"biblioteca": {"tech/laravel.md": "a1"}})
        escribir_json(self.organizacion / "projects/ajeno/devkit.lock.json", {"biblioteca": {"tech/octane.md": "b2"}})
        escribir(self.organizacion / "projects/ajeno/CLAUDE.md", "# Ajeno\n")
        parche = mock.patch.object(config, "RAIZ", self.central)
        parche.start()
        self.addCleanup(parche.stop)

    def cargar(self) -> dict:
        with redirect_stderr(io.StringIO()):
            return config.cargar()

    def migrar(self) -> None:
        with redirect_stdout(io.StringIO()):
            migracion.migrar(config.RAIZ, self.cargar())


class CargaTest(Repositorios):
    def test_devkit_toml_da_la_misma_configuracion_que_devkit_json(self) -> None:
        antes = self.cargar()

        self.migrar()

        self.assertEqual(antes, self.cargar())
        self.assertEqual({"ajeno": AJENO, "propio": PROPIO}, self.cargar()["projects"])

    def test_devkit_json_sigue_valiendo_y_pide_migrar(self) -> None:
        aviso = io.StringIO()

        with redirect_stderr(aviso):
            configuracion = config.cargar()

        self.assertEqual(["propio", "ajeno"], list(configuracion["projects"]))
        self.assertIn("devkit migrate", aviso.getvalue())

    def test_un_central_con_devkit_toml_se_reconoce(self) -> None:
        self.migrar()

        self.assertTrue(maquina.es_central(self.central))


class MigracionTest(Repositorios):
    def test_cambia_json_por_toml_en_cada_repositorio(self) -> None:
        self.migrar()

        for raiz in (self.central, self.organizacion):
            self.assertTrue((raiz / "devkit.toml").exists(), raiz)
            self.assertTrue((raiz / "devkit.lock").exists(), raiz)
            self.assertFalse((raiz / "devkit.json").exists(), raiz)
            self.assertEqual([], list(raiz.rglob("devkit.lock.json")), raiz)
        self.assertEqual("# Ajeno\n", (self.organizacion / "projects/ajeno/CLAUDE.md").read_text(encoding="utf-8"))

    def test_el_toml_lleva_proyectos_y_no_el_schema_json(self) -> None:
        self.migrar()

        datos = tomllib.loads((self.central / "devkit.toml").read_text(encoding="utf-8"))
        self.assertEqual(["global", "organizaciones", "proyectos"], list(datos))
        self.assertEqual(PROPIO, datos["proyectos"]["propio"])

    def test_un_bloqueo_por_organizacion_con_la_huella_de_cada_proyecto(self) -> None:
        self.migrar()

        bloqueo = tomllib.loads((self.organizacion / "devkit.lock").read_text(encoding="utf-8"))
        self.assertEqual({"version": 1, "proyectos": {"ajeno": {"biblioteca": {"tech/octane.md": "b2"}}}}, bloqueo)
        self.assertEqual({"tech/octane.md": "b2"}, biblioteca.adoptado(self.cargar(), "ajeno"))

    def test_migrar_dos_veces_no_cambia_nada(self) -> None:
        self.migrar()
        antes = {a: a.read_bytes() for r in (self.central, self.organizacion) for a in r.rglob("*") if a.is_file()}

        self.migrar()

        self.assertEqual(antes, {a: a.read_bytes() for r in (self.central, self.organizacion)
                                 for a in r.rglob("*") if a.is_file()})


class BloqueoTest(Repositorios):
    def test_apply_escribe_la_huella_en_el_bloqueo_de_la_organizacion(self) -> None:
        self.migrar()
        configuracion = self.cargar()
        (self.central / "library/tech/backend").mkdir(parents=True)
        (self.central / "library/tech/backend/octane.md").write_text("octane", encoding="utf-8")

        with mock.patch.object(config, "BIBLIOTECA", self.central / "library"), \
                mock.patch.object(config, "PERFILES", self.central / "profiles"):
            biblioteca.escribir_bloqueo(configuracion, "ajeno")

        bloqueo = tomllib.loads((self.organizacion / "devkit.lock").read_text(encoding="utf-8"))
        self.assertEqual(["tech/octane.md"], list(bloqueo["proyectos"]["ajeno"]["biblioteca"]))
        self.assertTrue((self.organizacion / "devkit.lock").read_text(encoding="utf-8").startswith("#"))

    def test_sin_migrar_el_bloqueo_sigue_junto_al_proyecto(self) -> None:
        configuracion = self.cargar()

        self.assertEqual(self.organizacion.resolve() / "projects/ajeno/devkit.lock.json",
                         biblioteca.ruta_del_bloqueo(configuracion, "ajeno"))
        self.assertEqual({"tech/octane.md": "b2"}, biblioteca.adoptado(configuracion, "ajeno"))


class MigrarDesdeLaCliTest(Repositorios):
    def setUp(self) -> None:
        super().setUp()
        entorno = mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: "",
                                               "XDG_CONFIG_HOME": str(self.central / "sin-maquina")})
        entorno.start()
        self.addCleanup(entorno.stop)
        self.addCleanup(config.fijar_raiz, config.RAIZ)

    def migrar_desde_la_cli(self, *opciones: str) -> tuple[int, str]:
        salida = io.StringIO()
        with redirect_stdout(salida), redirect_stderr(io.StringIO()), \
                mock.patch.object(cli.sys.stdin, "isatty", return_value=False):
            codigo = cli.main(["--central", str(self.central), "migrate", *opciones])
        return codigo, salida.getvalue()

    def test_sin_si_muestra_lo_que_haria_y_no_escribe(self) -> None:
        codigo, salida = self.migrar_desde_la_cli()

        self.assertEqual(1, codigo)
        self.assertIn("crear: central/devkit.toml", salida)
        self.assertIn("borrar: acme-devkit-config/projects/ajeno/devkit.lock.json", salida)
        self.assertTrue((self.central / "devkit.json").exists())

    def test_con_si_migra_y_la_segunda_vez_no_hay_nada(self) -> None:
        self.assertEqual(0, self.migrar_desde_la_cli("--si")[0])

        self.assertEqual((0, "migrate: sin cambios\n"), self.migrar_desde_la_cli())


if __name__ == "__main__":
    unittest.main()
