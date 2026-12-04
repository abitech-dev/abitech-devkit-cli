import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from abitech_devkit import config, maquina


def escribir(ruta: Path, texto: str) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


def central_en(carpeta: Path, datos: dict | None = None) -> Path:
    escribir(carpeta / "devkit.json", json.dumps(datos or {"global": {"destino": "~"}, "projects": {}}))
    (carpeta / "global").mkdir(parents=True, exist_ok=True)
    return carpeta


class LecturaTest(unittest.TestCase):
    def test_sin_archivo_no_hay_rutas_de_maquina(self) -> None:
        self.assertEqual({}, maquina.leer(Path(tempfile.mkdtemp()) / "machine.toml"))

    def test_lee_el_toml(self) -> None:
        archivo = Path(tempfile.mkdtemp()) / "machine.toml"
        escribir(archivo, 'central = "C:/central"\n\n[destinos]\nabitech-dev = "C:/x"\n')

        self.assertEqual({"central": "C:/central", "destinos": {"abitech-dev": "C:/x"}}, maquina.leer(archivo))

    def test_respeta_xdg_config_home(self) -> None:
        with mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": "/cfg"}):
            self.assertEqual(Path("/cfg/devkit/machine.toml"), maquina.ruta())


class CentralTest(unittest.TestCase):
    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        self.sin_variable = mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: ""})
        self.sin_variable.start()
        self.addCleanup(self.sin_variable.stop)

    def test_la_opcion_gana_a_la_maquina(self) -> None:
        indicada, de_la_maquina = central_en(self.raiz / "a"), central_en(self.raiz / "b")

        elegida = maquina.ubicar_central({"central": str(de_la_maquina)}, self.raiz, str(indicada))

        self.assertEqual(indicada.resolve(), elegida)

    def test_la_variable_gana_a_la_maquina(self) -> None:
        de_la_variable, de_la_maquina = central_en(self.raiz / "a"), central_en(self.raiz / "b")

        with mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: str(de_la_variable)}):
            elegida = maquina.ubicar_central({"central": str(de_la_maquina)}, self.raiz)

        self.assertEqual(de_la_variable.resolve(), elegida)

    def test_sin_indicacion_busca_desde_la_carpeta_actual_hacia_arriba(self) -> None:
        central = central_en(self.raiz / "central")
        adentro = central / "projects" / "demo"
        adentro.mkdir(parents=True)

        self.assertEqual(central.resolve(), maquina.ubicar_central({}, adentro))

    def test_una_ruta_que_no_es_central_se_rechaza(self) -> None:
        with self.assertRaises(SystemExit) as error:
            maquina.ubicar_central({"central": str(self.raiz)}, self.raiz)

        self.assertIn("no es un repositorio central", str(error.exception))

    def test_sin_nada_dice_como_indicarlo(self) -> None:
        with self.assertRaises(SystemExit) as error:
            maquina.ubicar_central({}, self.raiz)

        self.assertIn("machine.toml", str(error.exception))


class RutasDeLaMaquinaTest(unittest.TestCase):
    def setUp(self) -> None:
        self.central = central_en(Path(tempfile.mkdtemp()) / "central", {
            "global": {"destino": "~/.claude", "espejos": ["//viejo"]},
            "projects": {"fijo": {"destino": "C:/fijo", "modo": "privado"},
                         "suelto": {"modo": "privado"}},
        })

    def cargar(self, datos_de_maquina: dict) -> tuple[dict, str]:
        salida = io.StringIO()
        with mock.patch.object(config, "RAIZ", self.central), \
                mock.patch.object(config, "CONFIGURACION", self.central / "devkit.json"), redirect_stdout(salida):
            return config.cargar(datos_de_maquina), salida.getvalue()

    def test_la_maquina_pisa_destinos_y_espejos(self) -> None:
        configuracion, _ = self.cargar({"destinos": {"fijo": "D:/otro", "suelto": "D:/suelto"},
                                        "espejos": ["//nuevo"]})

        self.assertEqual("D:/otro", configuracion["projects"]["fijo"]["destino"])
        self.assertEqual("D:/suelto", configuracion["projects"]["suelto"]["destino"])
        self.assertEqual(["//nuevo"], configuracion["global"]["espejos"])

    def test_sin_destino_el_proyecto_queda_para_validar_y_se_marca(self) -> None:
        configuracion, _ = self.cargar({})

        self.assertIn("suelto", configuracion["projects"])
        self.assertEqual(["suelto"], configuracion["sin_destino"])

    def test_un_destino_de_un_proyecto_inexistente_se_avisa(self) -> None:
        _, salida = self.cargar({"destinos": {"fantasma": "C:/x", "suelto": "C:/s"}})

        self.assertIn("fantasma", salida)

    def test_la_maquina_puede_mover_una_organizacion(self) -> None:
        organizacion = Path(tempfile.mkdtemp()) / "en-otro-disco"
        escribir(organizacion / "devkit.json",
                 json.dumps({"projects": {"ajeno": {"destino": "C:/ajeno", "modo": "privado"}}}))

        configuracion, _ = self.cargar({"organizaciones": {"otra": str(organizacion)},
                                        "destinos": {"suelto": "C:/s"}})

        self.assertIn("ajeno", configuracion["projects"])
        self.assertEqual(organizacion.resolve() / "projects" / "ajeno", configuracion["carpetas"]["ajeno"])


if __name__ == "__main__":
    unittest.main()
