import io
import os
import tempfile
import tomllib
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from abitech_devkit import biblioteca, config, maquina
from abitech_devkit.errores import DevkitError

GLOBAL = {"destino": "~/.claude", "rutas": ["rules/core", "hooks"], "agentes": ["claude"]}
PROPIO = {"modo": "compartido", "extends": ["laravel-package"],
          "practicas": ["branching/github-flow", "release/merge-to-main", "environments/local-prod"],
          "muestras": ["src/PaymentManager.php"]}
AJENO = {"modo": "privado", "mas": ["octane"]}


def escribir_configuracion(carpeta: Path, datos: dict) -> None:
    config.escribir_toml(carpeta / config.CONFIGURACION, datos, "")


class OrganizacionesTest(unittest.TestCase):
    def setUp(self) -> None:
        carpeta = Path(tempfile.mkdtemp())
        self.central = carpeta / "central"
        self.organizacion = carpeta / "acme-devkit-config"
        escribir_configuracion(self.organizacion,
                               {"global": {"destino": "~", "rutas": []}, "proyectos": {"erp": {"modo": "privado"}}})
        self.datos = {"global": {"destino": "~", "rutas": []},
                      "proyectos": {"propio": {"modo": "privado"}}}
        self.maquina = {"organizaciones": {"acme": str(self.organizacion)}}

    def cargar(self) -> dict:
        escribir_configuracion(self.central, self.datos)
        with redirect_stderr(io.StringIO()):
            return config.cargar(self.central, self.maquina)

    def test_suma_los_proyectos_de_cada_organizacion(self) -> None:
        configuracion = self.cargar()

        self.assertEqual(sorted(configuracion["proyectos"]), ["erp", "propio"])

    def test_guarda_cada_proyecto_en_el_repositorio_de_su_organizacion(self) -> None:
        configuracion = self.cargar()

        self.assertEqual(config.carpeta_del_proyecto(configuracion, "erp"),
                         self.organizacion.resolve() / "projects" / "erp")
        self.assertEqual(config.carpeta_del_proyecto(configuracion, "propio"),
                         self.central.resolve() / "projects" / "propio")

    def test_el_bloqueo_vive_junto_al_proyecto_de_la_organizacion(self) -> None:
        configuracion = self.cargar()

        self.assertEqual(biblioteca.ruta_del_bloqueo(configuracion, "erp"),
                         self.organizacion.resolve() / "devkit.lock")

    def test_una_ruta_relativa_de_la_maquina_parte_de_la_carpeta_actual(self) -> None:
        self.maquina["organizaciones"]["acme"] = self.organizacion.name
        anterior = Path.cwd()
        os.chdir(self.organizacion.parent)
        self.addCleanup(os.chdir, anterior)

        configuracion = self.cargar()

        self.assertEqual(sorted(configuracion["proyectos"]), ["erp", "propio"])

    def test_rechaza_una_organizacion_con_el_nombre_de_la_principal(self) -> None:
        self.maquina["organizaciones"] = {"central": str(self.organizacion)}

        with self.assertRaisesRegex(DevkitError, "«central».*principal"):
            self.cargar()

    def test_rechaza_un_proyecto_repetido_entre_organizaciones(self) -> None:
        self.datos["proyectos"]["erp"] = {"modo": "privado"}

        with self.assertRaises(DevkitError) as error:
            self.cargar()
        self.assertIn("erp", str(error.exception))

    def cargar_desde_el_central(self) -> config.Contexto:
        escribir_configuracion(self.central, self.datos)
        with redirect_stderr(io.StringIO()):
            return config.cargar(self.central, self.maquina)["contexto"]

    def test_la_base_de_una_organizacion_va_entre_el_central_y_los_packs(self) -> None:
        contexto = self.cargar_desde_el_central()

        self.assertEqual([self.central.resolve() / "global", self.organizacion.resolve() / "global"],
                         contexto.capas("global"))

    def test_una_pieza_de_la_base_que_solo_tiene_la_organizacion_se_toma_de_ella(self) -> None:
        skill = self.organizacion / "global" / "skills" / "propia" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("# Propia\n", encoding="utf-8")

        contexto = self.cargar_desde_el_central()

        self.assertEqual(self.organizacion.resolve() / "global", contexto.ubicar("global", "skills/propia"))

    def test_la_biblioteca_de_una_organizacion_no_es_capa(self) -> None:
        contexto = self.cargar_desde_el_central()

        self.assertEqual([self.central.resolve() / "library"], contexto.capas("library"))

    def test_suma_las_rutas_de_la_base_de_cada_organizacion(self) -> None:
        escribir_configuracion(self.organizacion, {
            "global": {"destino": "~", "rutas": ["hooks", "skills/propia"], "rutas_personales": ["skills/propia"],
                       "plugins_personales": ["diagramas@acme"]},
            "proyectos": {"erp": {"modo": "privado"}}})
        self.datos["global"]["rutas"] = ["hooks"]

        base = self.cargar()["global"]

        self.assertEqual(["hooks", "skills/propia"], base["rutas"])
        self.assertEqual(["skills/propia"], base["rutas_personales"])
        self.assertEqual(["diagramas@acme"], base["plugins_personales"])

    def test_omite_la_organizacion_que_no_esta_en_la_maquina(self) -> None:
        self.maquina["organizaciones"]["ausente"] = str(self.central.with_name("ausente-devkit-config"))
        salida = io.StringIO()

        with redirect_stdout(salida):
            configuracion = self.cargar()

        self.assertEqual(sorted(configuracion["proyectos"]), ["erp", "propio"])
        self.assertIn("ausente", salida.getvalue())

    def test_la_organizacion_que_es_el_principal_no_se_carga_dos_veces(self) -> None:
        escribir_configuracion(self.central, self.datos)
        maquina = {"organizaciones": {**self.maquina["organizaciones"], "propia": str(self.central)}}

        with redirect_stderr(io.StringIO()):
            configuracion = config.cargar(self.central, maquina)

        self.assertEqual(sorted(configuracion["proyectos"]), ["erp", "propio"])
        self.assertEqual([self.organizacion.resolve()], [o.raiz for o in configuracion["contexto"].organizaciones])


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
    """Un central y una organización, cada uno con `devkit.toml` y `devkit.lock`."""

    def setUp(self) -> None:
        carpeta = Path(tempfile.mkdtemp())
        self.central, self.organizacion = carpeta / "central", carpeta / "acme-devkit-config"
        (self.central / "global").mkdir(parents=True)
        config.escribir_toml(self.central / "devkit.toml", {
            "global": GLOBAL, "proyectos": {"propio": PROPIO}}, "# Central")
        config.escribir_toml(self.organizacion / "devkit.toml", {"proyectos": {"ajeno": AJENO}}, "# Acme")
        config.escribir_toml(self.organizacion / "devkit.lock", {
            "version": 1, "proyectos": {"ajeno": {"biblioteca": {"tech/octane.md": "b2"}}}}, "# Bloqueo")

    def cargar(self) -> dict:
        return config.cargar(self.central, {"organizaciones": {"acme": str(self.organizacion)}})


class CargaTest(Repositorios):
    def test_suma_los_proyectos_de_cada_organizacion(self) -> None:
        self.assertEqual({"ajeno": AJENO, "propio": PROPIO}, self.cargar()["proyectos"])

    def test_un_central_con_devkit_toml_se_reconoce(self) -> None:
        self.assertTrue(maquina.es_central(self.central))


if __name__ == "__main__":
    unittest.main()
