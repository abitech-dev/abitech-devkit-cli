import unittest
from unittest import mock

from test_biblioteca import Biblioteca, como_cargada

from abitech_devkit import biblioteca, esquema
from abitech_devkit.config import escribir_json, escribir_toml

LISTA = {"type": "array", "items": {"type": "string", "pattern": "^[a-z]+$"}, "uniqueItems": True, "minItems": 1}
PROYECTO = {"type": "object", "additionalProperties": False, "required": ["modo"],
            "properties": {"modo": {"enum": ["privado", "compartido"]}, "mas": LISTA}}
HUELLA = "0" * 64


class ValidarTest(unittest.TestCase):
    def test_un_documento_valido_no_da_errores(self) -> None:
        self.assertEqual([], esquema.validar({"modo": "privado", "mas": ["seo"]}, PROYECTO, "demo"))

    def test_una_clave_desconocida(self) -> None:
        self.assertEqual(["demo: clave desconocida «stack»"],
                         esquema.validar({"modo": "privado", "stack": []}, PROYECTO, "demo"))

    def test_una_clave_obligatoria_que_falta(self) -> None:
        self.assertEqual(["demo: falta «modo»"], esquema.validar({}, PROYECTO, "demo"))

    def test_un_valor_fuera_del_enum(self) -> None:
        self.assertEqual(["demo.modo: «publico» no es privado ni compartido"],
                         esquema.validar({"modo": "publico"}, PROYECTO, "demo"))

    def test_los_errores_de_una_lista_dicen_su_posicion(self) -> None:
        errores = esquema.validar({"modo": "privado", "mas": ["seo", "SEO", "seo"]}, PROYECTO, "demo")

        self.assertEqual(["demo.mas[1]: «SEO» no cumple ^[a-z]+$", "demo.mas: repite «seo»"], errores)

    def test_el_tipo_y_el_minimo_de_elementos(self) -> None:
        self.assertEqual(["demo.mas: debe ser una lista"], esquema.validar({"modo": "privado", "mas": "seo"}, PROYECTO, "demo"))
        self.assertEqual(["demo.mas: necesita al menos 1 elemento"],
                         esquema.validar({"modo": "privado", "mas": []}, PROYECTO, "demo"))

    def test_un_booleano_no_es_un_entero(self) -> None:
        self.assertEqual(["v: debe ser un entero"], esquema.validar(True, {"type": "integer"}, "v"))

    def test_const_y_propiedades_adicionales_con_esquema(self) -> None:
        bloqueo = {"type": "object", "properties": {"version": {"const": 1}},
                   "additionalProperties": {"type": "string"}}

        self.assertEqual(["lock.version: debe valer 1", "lock.otro: debe ser un texto"],
                         esquema.validar({"version": 2, "otro": 3}, bloqueo, "lock"))

    def test_una_palabra_del_esquema_que_no_conoce_falla(self) -> None:
        with self.assertRaisesRegex(ValueError, "oneOf"):
            esquema.validar("x", {"oneOf": []}, "v")


class EsquemasDelPaqueteTest(unittest.TestCase):
    def test_cada_esquema_usa_solo_lo_que_el_validador_conoce(self) -> None:
        for nombre in esquema.NOMBRES:
            with self.subTest(nombre):
                self.assertEqual([], esquema.palabras_desconocidas(esquema.cargar(nombre)))

    def test_la_configuracion_actual_es_valida(self) -> None:
        documento = {"global": {"destino": "~/.claude", "rutas": ["rules/core"], "agentes": ["claude", "agents-md"]},
                     "proyectos": {"demo": {"modo": "compartido", "extends": ["laravel-inertia-vue"],
                                            "practicas": ["branching/trunk-based"], "muestras": ["app/X.php"]}}}

        self.assertEqual([], esquema.validar(documento, esquema.cargar("devkit"), "devkit.toml"))

    def test_lo_de_una_maquina_no_es_del_esquema(self) -> None:
        documento = {"global": {"destino": "~/.claude", "rutas": [], "espejos": ["//wsl/home"]},
                     "organizaciones": {"acme": "../acme-devkit-config"},
                     "proyectos": {"demo": {"modo": "privado", "destino": "C:/dev/demo"}}}

        self.assertEqual(["devkit.toml.global: clave desconocida «espejos»",
                          "devkit.toml: clave desconocida «organizaciones»",
                          "devkit.toml.proyectos.demo: clave desconocida «destino»"],
                         esquema.validar(documento, esquema.cargar("devkit"), "devkit.toml"))

    def test_toda_organizacion_lleva_su_global(self) -> None:
        documento = {"proyectos": {"demo": {"modo": "privado"}}}

        self.assertEqual(["devkit.toml: falta «global»"], esquema.validar(documento, esquema.cargar("devkit"), "devkit.toml"))

    def test_un_agente_de_un_plugin_es_valido(self) -> None:
        documento = {"global": {"destino": "~/.claude", "rutas": []},
                     "proyectos": {"demo": {"modo": "privado", "agentes": ["cursor"]}}}

        self.assertEqual([], esquema.validar(documento, esquema.cargar("devkit"), "devkit.toml"))

    def test_el_nombre_de_un_proyecto_sigue_el_patron_del_esquema(self) -> None:
        otro_patron = {"properties": {"proyectos": {"propertyNames": {"pattern": "^[a-z]+$"}}}}

        self.assertIsNone(biblioteca.rechazo_del_nombre("mi_App-2"))
        self.assertIsNotNone(biblioteca.rechazo_del_nombre("api.v2"))
        with mock.patch.object(biblioteca.esquema, "cargar", return_value=otro_patron):
            self.assertIsNotNone(biblioteca.rechazo_del_nombre("mi_App-2"))

    def test_el_bloqueo_exige_huellas_sha256(self) -> None:
        bloqueo = {"version": 1, "proyectos": {"demo": {"biblioteca": {"tech/laravel.md": "a1"}}}}

        self.assertEqual(["devkit.lock.proyectos.demo.biblioteca.tech/laravel.md: «a1» no cumple ^[0-9a-f]{64}$"],
                         esquema.validar(bloqueo, esquema.cargar("devkit-lock"), "devkit.lock"))


class RevisarContraLosEsquemasTest(Biblioteca):
    def test_un_proyecto_sin_modo(self) -> None:
        configuracion = self.configuracion(extends=["laravel-base"])
        del configuracion["proyectos"]["demo"]["modo"]

        self.assertIn("demo: falta «modo»", biblioteca.revisar(como_cargada(configuracion)))

    def test_un_modo_desconocido(self) -> None:
        errores = biblioteca.revisar(como_cargada(self.configuracion(extends=["laravel-base"], modo="publico")))

        self.assertIn("demo.modo: «publico» no es privado ni compartido", errores)

    def test_el_proyecto_recibe_tambien_sus_errores_anidados(self) -> None:
        configuracion = self.configuracion(extends=["laravel-base"], modo="publico", stack=[])

        self.assertEqual(["clave desconocida «stack»", "modo: «publico» no es privado ni compartido"],
                         sorted(biblioteca.errores_del_proyecto(como_cargada(configuracion), "demo")))

    def test_un_perfil_con_un_nombre_invalido(self) -> None:
        escribir_json(self.perfiles / "mal.json", {"reglas": ["Laravel"]})

        errores = biblioteca.revisar(como_cargada(self.configuracion(extends=["laravel-base"])))

        self.assertIn("perfil mal.reglas[0]: «Laravel» no cumple ^[a-z0-9-]+(/[a-z0-9-]+)*$", errores)

    def test_el_catalogo_con_una_clave_desconocida(self) -> None:
        escribir_json(self.biblioteca / "catalog.json", {"tech/vue": {"necesita": ["tech/laravel"]}})

        errores = biblioteca.revisar(como_cargada(self.configuracion(extends=["laravel-base"])))

        self.assertIn("catálogo.tech/vue: clave desconocida «necesita»", errores)

    def test_un_bloqueo_con_una_huella_rota(self) -> None:
        escribir_toml(self.raiz / "devkit.toml", {"proyectos": {}}, "")
        escribir_toml(self.raiz / "devkit.lock", {"version": 1, "proyectos": {"demo": {"biblioteca": {
            "tech/laravel.md": HUELLA, "tech/vue.md": "a1"}}}}, "")
        configuracion = self.configuracion(extends=["laravel-base"])
        configuracion["carpetas"] = {"demo": self.raiz / "projects/demo"}

        errores = biblioteca.revisar(como_cargada(configuracion))

        self.assertIn(f"{self.raiz / 'devkit.lock'}.proyectos.demo.biblioteca.tech/vue.md: «a1» no cumple ^[0-9a-f]{{64}}$",
                      errores)


if __name__ == "__main__":
    unittest.main()
