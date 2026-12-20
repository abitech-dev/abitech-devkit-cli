import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from abitech_devkit import config, maquina
from abitech_devkit.errores import DevkitError


def escribir(ruta: Path, texto: str) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


def central_en(carpeta: Path, datos: dict | None = None) -> Path:
    config.escribir_toml(carpeta / "devkit.toml", datos or {"global": {"destino": "~"}, "proyectos": {}}, "")
    (carpeta / "global").mkdir(parents=True, exist_ok=True)
    return carpeta


class PythonDeLosHooksTest(unittest.TestCase):
    def test_prefiere_python_si_existe(self) -> None:
        with mock.patch("shutil.which", return_value="/usr/bin/x"):
            self.assertEqual("python", maquina.python_de_hooks())

    def test_sin_python_usa_python3(self) -> None:
        with mock.patch("shutil.which", side_effect=lambda p: "/usr/bin/python3" if p == "python3" else None):
            self.assertEqual("python3", maquina.python_de_hooks())

    def test_sin_ninguno_deja_python(self) -> None:
        with mock.patch("shutil.which", return_value=None):
            self.assertEqual("python", maquina.python_de_hooks())

    def test_en_wsl_pregunta_a_la_distribucion(self) -> None:
        maquina.python_de_wsl.cache_clear()
        respuesta = mock.Mock(stdout="/usr/bin/python3\n")
        with mock.patch("subprocess.run", return_value=respuesta) as correr:
            python = maquina.python_de_hooks(Path("//wsl.localhost/Ubuntu/home/persona/.claude"))

        self.assertEqual("python3", python)
        self.assertEqual(["wsl.exe", "-d", "Ubuntu"], correr.call_args.args[0][:3])


class LecturaTest(unittest.TestCase):
    def test_sin_archivo_no_hay_rutas_de_maquina(self) -> None:
        self.assertEqual({}, maquina.leer(Path(tempfile.mkdtemp()) / "machine.toml"))

    def test_lee_el_toml(self) -> None:
        archivo = Path(tempfile.mkdtemp()) / "machine.toml"
        escribir(archivo, 'central = "C:/central"\n\n[destinos]\nabitech-dev = "C:/x"\n')

        self.assertEqual({"central": "C:/central", "destinos": {"abitech-dev": "C:/x"}}, maquina.leer(archivo))

    def test_un_toml_mal_escrito_dice_archivo_linea_y_pista(self) -> None:
        carpeta = Path(tempfile.mkdtemp())
        for archivo, leer in ((carpeta / "machine.toml", maquina.leer),
                              (carpeta / "devkit.toml", lambda _: maquina.configuracion_de(carpeta))):
            escribir(archivo, '[destinos]\njuguete = "C:\\Users\\yo\\juguete"\n')

            with self.subTest(archivo=archivo.name), self.assertRaises(DevkitError) as error:
                leer(archivo)

            self.assertIn(f"{archivo}: TOML mal escrito en la línea 2, columna", str(error.exception))
            self.assertIn("barras «/»", str(error.exception))

    def test_un_bom_al_inicio_se_ignora(self) -> None:
        # PowerShell 5.1 escribe UTF-8 con BOM en `Out-File -Encoding utf8`.
        carpeta = Path(tempfile.mkdtemp())
        (carpeta / "machine.toml").write_text('central = "C:/central"\n', encoding="utf-8-sig")
        (carpeta / "devkit.toml").write_text('[proyectos.demo]\nmodo = "privado"\n', encoding="utf-8-sig")
        (carpeta / "perfil.json").write_text('{"reglas": ["php"]}\n', encoding="utf-8-sig")

        self.assertEqual({"central": "C:/central"}, maquina.leer(carpeta / "machine.toml"))
        self.assertEqual({"proyectos": {"demo": {"modo": "privado"}}}, maquina.configuracion_de(carpeta))
        self.assertEqual({"reglas": ["php"]}, config.leer_json(carpeta / "perfil.json"))

    def test_anotar_tras_un_bom_suma_a_la_tabla_que_ya_existe(self) -> None:
        archivo = Path(tempfile.mkdtemp()) / "machine.toml"
        archivo.write_text('[destinos]\nweb = "C:/web"\n', encoding="utf-8-sig")

        maquina.anotar(archivo, "destinos", "api", "C:/api")

        self.assertEqual({"destinos": {"web": "C:/web", "api": "C:/api"}}, maquina.leer(archivo))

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
        with self.assertRaises(DevkitError) as error:
            maquina.ubicar_central({"central": str(self.raiz)}, self.raiz)

        self.assertIn("no sirve como repositorio de configuración principal", str(error.exception))

    def test_sin_nada_dice_como_indicarlo(self) -> None:
        with self.assertRaises(DevkitError) as error:
            maquina.ubicar_central({}, self.raiz)

        self.assertIn("machine.toml", str(error.exception))
        self.assertIn("No se encuentra el repositorio de configuración.", str(error.exception))

    def test_un_repositorio_con_global_y_sin_carpeta_global_es_central(self) -> None:
        escribir(self.raiz / "devkit.toml", 'paquetes = ["estandar"]\n\n[global]\ndestino = "~/.claude"\n')

        self.assertTrue(maquina.es_central(self.raiz))

    def test_un_repositorio_de_organizacion_sin_global_no_es_central(self) -> None:
        escribir(self.raiz / "devkit.toml", '[proyectos.demo]\nmodo = "privado"\n')
        (self.raiz / "global").mkdir()

        self.assertFalse(maquina.es_central(self.raiz))


class UnirTest(unittest.TestCase):
    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())
        self.central = central_en(self.raiz / "central")
        self.archivo = self.raiz / "config" / "devkit" / "machine.toml"

    def test_sin_machine_toml_lo_crea_con_el_central(self) -> None:
        maquina.unir(self.central, self.archivo)

        self.assertEqual(self.central.resolve(), maquina.expandir(maquina.leer(self.archivo)["central"]))

    def test_conserva_lo_que_ya_tenia_la_maquina(self) -> None:
        escribir(self.archivo, '# Carpetas de esta máquina.\n\n[destinos]\ndemo = "C:/demo"\n')

        maquina.unir(self.central, self.archivo)

        texto = self.archivo.read_text(encoding="utf-8")
        self.assertIn("# Carpetas de esta máquina.", texto)
        self.assertEqual({"demo": "C:/demo"}, maquina.leer(self.archivo)["destinos"])
        self.assertEqual(self.central.resolve(), maquina.expandir(maquina.leer(self.archivo)["central"]))

    def test_el_mismo_central_no_cambia_el_archivo(self) -> None:
        maquina.unir(self.central, self.archivo)
        antes = self.archivo.read_text(encoding="utf-8")

        maquina.unir(self.central, self.archivo)

        self.assertEqual(antes, self.archivo.read_text(encoding="utf-8"))

    def test_otro_central_se_rechaza_sin_escribir(self) -> None:
        escribir(self.archivo, 'central = "C:/otro"\n')

        with self.assertRaises(DevkitError) as error:
            maquina.unir(self.central, self.archivo)

        self.assertIn("C:/otro", str(error.exception))
        self.assertEqual('central = "C:/otro"\n', self.archivo.read_text(encoding="utf-8"))

    def test_otra_organizacion_se_suma_junto_a_la_principal(self) -> None:
        escribir(self.archivo, '# Carpetas de esta máquina.\ncentral = "C:/principal"\n')
        organizacion = self.raiz / "acme-devkit-config"
        escribir(organizacion / "devkit.toml", '[proyectos.erp]\nmodo = "privado"\n')

        maquina.sumar_organizacion(organizacion, self.archivo)

        datos = maquina.leer(self.archivo)
        self.assertEqual("C:/principal", datos["central"])
        self.assertEqual(organizacion.resolve(), maquina.expandir(datos["organizaciones"]["acme"]))
        self.assertIn("# Carpetas de esta máquina.", self.archivo.read_text(encoding="utf-8"))

    def test_la_organizacion_se_suma_a_la_tabla_que_ya_existe(self) -> None:
        escribir(self.archivo, 'central = "C:/principal"\n\n[organizaciones]\notra = "C:/otra"\n\n'
                               '[destinos]\ndemo = "C:/demo"\n')
        organizacion = self.raiz / "acme"
        escribir(organizacion / "devkit.toml", "[proyectos]\n")

        maquina.sumar_organizacion(organizacion, self.archivo)

        datos = maquina.leer(self.archivo)
        self.assertEqual({"otra", "acme"}, set(datos["organizaciones"]))
        self.assertEqual({"demo": "C:/demo"}, datos["destinos"])

    def test_la_misma_organizacion_no_cambia_el_archivo(self) -> None:
        organizacion = self.raiz / "acme-devkit-config"
        escribir(organizacion / "devkit.toml", "[proyectos]\n")
        escribir(self.archivo, 'central = "C:/principal"\n')
        maquina.sumar_organizacion(organizacion, self.archivo)
        antes = self.archivo.read_text(encoding="utf-8")

        maquina.sumar_organizacion(organizacion, self.archivo)

        self.assertEqual(antes, self.archivo.read_text(encoding="utf-8"))

    def test_una_carpeta_sin_devkit_toml_no_se_suma(self) -> None:
        escribir(self.archivo, 'central = "C:/principal"\n')

        with self.assertRaises(DevkitError):
            maquina.sumar_organizacion(self.raiz / "vacia", self.archivo)

        self.assertEqual('central = "C:/principal"\n', self.archivo.read_text(encoding="utf-8"))

    def test_un_repositorio_sin_global_se_rechaza(self) -> None:
        organizacion = self.raiz / "organizacion"
        escribir(organizacion / "devkit.toml", '[proyectos.demo]\nmodo = "privado"\n')

        with self.assertRaises(DevkitError) as error:
            maquina.unir(organizacion, self.archivo)

        self.assertIn("[global]", str(error.exception))
        self.assertFalse(self.archivo.exists())


class RutasDeLaMaquinaTest(unittest.TestCase):
    def setUp(self) -> None:
        self.central = central_en(Path(tempfile.mkdtemp()) / "central", {
            "global": {"destino": "~/.claude", "espejos": ["//viejo"]},
            "proyectos": {"fijo": {"destino": "C:/fijo", "modo": "privado"},
                         "suelto": {"modo": "privado"}},
        })

    def cargar(self, datos_de_maquina: dict) -> tuple[dict, str]:
        salida = io.StringIO()
        with redirect_stdout(salida), redirect_stderr(io.StringIO()):
            return config.cargar(self.central, datos_de_maquina), salida.getvalue()

    def test_la_maquina_pisa_destinos_y_espejos(self) -> None:
        configuracion, _ = self.cargar({"destinos": {"fijo": "D:/otro", "suelto": "D:/suelto"},
                                        "espejos": ["//nuevo"]})

        self.assertEqual("D:/otro", configuracion["proyectos"]["fijo"]["destino"])
        self.assertEqual("D:/suelto", configuracion["proyectos"]["suelto"]["destino"])
        self.assertEqual(["//nuevo"], configuracion["global"]["espejos"])

    def test_sin_destino_el_proyecto_queda_para_validar_y_se_marca(self) -> None:
        configuracion, _ = self.cargar({})

        self.assertIn("suelto", configuracion["proyectos"])
        self.assertEqual(["fijo", "suelto"], configuracion["sin_destino"])
        self.assertNotIn("espejos", configuracion["global"])

    def test_un_destino_de_un_proyecto_inexistente_se_avisa(self) -> None:
        _, salida = self.cargar({"destinos": {"fantasma": "C:/x", "suelto": "C:/s"}})

        self.assertIn("fantasma", salida)

    def test_la_maquina_puede_mover_una_organizacion(self) -> None:
        organizacion = Path(tempfile.mkdtemp()) / "en-otro-disco"
        config.escribir_toml(organizacion / "devkit.toml",
                             {"proyectos": {"ajeno": {"destino": "C:/ajeno", "modo": "privado"}}}, "")

        configuracion, _ = self.cargar({"organizaciones": {"otra": str(organizacion)},
                                        "destinos": {"suelto": "C:/s"}})

        self.assertIn("ajeno", configuracion["proyectos"])
        self.assertEqual(organizacion.resolve() / "projects" / "ajeno", configuracion["carpetas"]["ajeno"])


if __name__ == "__main__":
    unittest.main()
