import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from abitech_devkit import biblioteca, config
from abitech_devkit.errores import DevkitError


def escribir_json(ruta: Path, datos: dict) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos), encoding="utf-8")


class OrganizacionesTest(unittest.TestCase):
    def setUp(self) -> None:
        carpeta = Path(tempfile.mkdtemp())
        self.central = carpeta / "central"
        self.organizacion = carpeta / "acme-devkit-config"
        escribir_json(self.organizacion / "devkit.json",
                      {"projects": {"erp": {"destino": "C:/erp", "modo": "privado"}}})
        self.archivo = self.central / "devkit.json"
        self.datos = {"global": {"destino": "~", "rutas": []},
                      "organizaciones": {"acme": "../acme-devkit-config"},
                      "projects": {"propio": {"destino": "C:/propio", "modo": "privado"}}}

    def cargar(self) -> dict:
        escribir_json(self.archivo, self.datos)
        with mock.patch.object(config, "RAIZ", self.central), redirect_stderr(io.StringIO()):
            return config.cargar()

    def test_suma_los_proyectos_de_cada_organizacion(self) -> None:
        configuracion = self.cargar()

        self.assertEqual(sorted(configuracion["projects"]), ["erp", "propio"])

    def test_guarda_cada_proyecto_en_el_repositorio_de_su_organizacion(self) -> None:
        configuracion = self.cargar()

        self.assertEqual(config.carpeta_del_proyecto(configuracion, "erp"),
                         self.organizacion.resolve() / "projects" / "erp")
        self.assertEqual(config.carpeta_del_proyecto(configuracion, "propio"),
                         self.central / "projects" / "propio")

    def test_el_bloqueo_vive_junto_al_proyecto_de_la_organizacion(self) -> None:
        configuracion = self.cargar()

        self.assertEqual(biblioteca.ruta_del_bloqueo(configuracion, "erp"),
                         self.organizacion.resolve() / "projects" / "erp" / "devkit.lock.json")

    def test_rechaza_un_proyecto_repetido_entre_organizaciones(self) -> None:
        self.datos["projects"]["erp"] = {"destino": "C:/otra", "modo": "privado"}

        with self.assertRaises(DevkitError) as error:
            self.cargar()
        self.assertIn("erp", str(error.exception))

    def cargar_desde_el_central(self) -> dict:
        escribir_json(self.archivo, self.datos)
        self.addCleanup(config.fijar_raiz, config.RAIZ)
        config.fijar_raiz(self.central)
        with redirect_stderr(io.StringIO()):
            return config.cargar()

    def test_la_base_de_una_organizacion_va_entre_el_central_y_los_packs(self) -> None:
        self.cargar_desde_el_central()

        self.assertEqual([self.central.resolve() / "global", self.organizacion.resolve() / "global"],
                         config.capas("global"))

    def test_una_pieza_de_la_base_que_solo_tiene_la_organizacion_se_toma_de_ella(self) -> None:
        skill = self.organizacion / "global" / "skills" / "propia" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("# Propia\n", encoding="utf-8")

        self.cargar_desde_el_central()

        self.assertEqual(self.organizacion.resolve() / "global", config.ubicar("global", "skills/propia"))

    def test_la_biblioteca_de_una_organizacion_no_es_capa(self) -> None:
        self.cargar_desde_el_central()

        self.assertEqual([self.central.resolve() / "library"], config.capas("library"))

    def test_suma_las_rutas_de_la_base_de_cada_organizacion(self) -> None:
        escribir_json(self.organizacion / "devkit.json", {
            "global": {"destino": "~", "rutas": ["hooks", "skills/propia"], "rutas_personales": ["skills/propia"],
                       "plugins_personales": ["diagramas@acme"]},
            "projects": {"erp": {"destino": "C:/erp", "modo": "privado"}}})
        self.datos["global"]["rutas"] = ["hooks"]

        base = self.cargar()["global"]

        self.assertEqual(["hooks", "skills/propia"], base["rutas"])
        self.assertEqual(["skills/propia"], base["rutas_personales"])
        self.assertEqual(["diagramas@acme"], base["plugins_personales"])

    def test_omite_la_organizacion_que_no_esta_en_la_maquina(self) -> None:
        self.datos["organizaciones"]["ausente"] = "../ausente-devkit-config"
        salida = io.StringIO()

        with redirect_stdout(salida):
            configuracion = self.cargar()

        self.assertEqual(sorted(configuracion["projects"]), ["erp", "propio"])
        self.assertIn("ausente", salida.getvalue())


if __name__ == "__main__":
    unittest.main()
