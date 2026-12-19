import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from test_biblioteca import escribir

from abitech_devkit import cli, config, deteccion, esquema, maquina

CATALOGO = {
    "tech/laravel": {"detectar": [{"archivo": "composer.json", "dependencia": "laravel/framework"}]},
    "tech/laravel-testing": {"detectar": [{"archivo": "composer.json", "dependencia": "pestphp/pest"},
                                          {"archivo": "composer.json", "dependencia": "phpunit/phpunit"}]},
    "tech/vue": {"detectar": [{"archivo": "package.json", "dependencia": "vue"}]},
    "tech/tailwind": {"detectar": [{"archivo": "package.json", "dependencia": "tailwindcss"}]},
    "tech/django": {"detectar": [{"archivo": "pyproject.toml", "dependencia": "django"}]},
    "tech/python-testing": {"detectar": [{"archivo": "pyproject.toml", "dependencia": "pytest"}]},
    "tech/aspnet-core": {"detectar": [{"archivo": "*/*.csproj", "contiene": "Microsoft.NET.Sdk.Web"}]},
    "tech/astro": {"detectar": [{"archivo": "astro.config.*"}]},
}
PERFILES = {
    "laravel-vue": {"reglas": ["laravel", "vue", "laravel-testing", "ux-ui"]},
    "laravel-vue-tailwind": {"reglas": ["laravel", "vue", "tailwind"]},
    "solo-laravel": {"reglas": ["laravel"]},
}


class DeteccionTest(unittest.TestCase):
    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        self.central, self.proyecto = raiz / "central", raiz / "mi-app"
        escribir(self.central / "library/catalog.json", json.dumps(CATALOGO))
        for nombre, perfil in PERFILES.items():
            escribir(self.central / f"profiles/{nombre}.json", json.dumps(perfil))
        self.proyecto.mkdir()
        self.contexto = config.Contexto(self.central)

    def detectadas(self) -> list[str]:
        return deteccion.reglas_detectadas(self.contexto, self.proyecto)

    def test_una_dependencia_de_composer_detecta_su_regla(self) -> None:
        escribir(self.proyecto / "composer.json", json.dumps({
            "require": {"laravel/framework": "^12.0"}, "require-dev": {"pestphp/pest": "^3.0"}}))

        self.assertEqual(["laravel", "laravel-testing"], self.detectadas())

    def test_una_dependencia_de_desarrollo_de_package_json_cuenta(self) -> None:
        escribir(self.proyecto / "package.json", json.dumps({"devDependencies": {"tailwindcss": "^4.0"}}))

        self.assertEqual(["tailwind"], self.detectadas())

    def test_pyproject_compara_el_nombre_sin_version_ni_mayusculas(self) -> None:
        escribir(self.proyecto / "pyproject.toml", '[project]\nname = "x"\ndependencies = ["Django>=5.2"]\n\n'
                                                   '[dependency-groups]\ndev = ["pytest[cov]>=8"]\n')

        self.assertEqual(["django", "python-testing"], self.detectadas())

    def test_un_archivo_que_contiene_un_texto_detecta_su_regla(self) -> None:
        escribir(self.proyecto / "Api/Api.csproj", '<Project Sdk="Microsoft.NET.Sdk.Web"></Project>')

        self.assertEqual(["aspnet-core"], self.detectadas())

    def test_basta_que_exista_el_archivo(self) -> None:
        escribir(self.proyecto / "astro.config.mjs", "export default {}")

        self.assertEqual(["astro"], self.detectadas())

    def test_sin_la_dependencia_no_detecta_nada(self) -> None:
        escribir(self.proyecto / "composer.json", json.dumps({"require": {"php": "^8.3"}}))

        self.assertEqual([], self.detectadas())

    def test_un_manifiesto_ilegible_no_detecta_nada(self) -> None:
        escribir(self.proyecto / "package.json", "{ no es json")

        self.assertEqual([], self.detectadas())

    def test_propone_el_perfil_que_mas_cubre_y_suma_lo_demas(self) -> None:
        propuesta = deteccion.propuesta(self.contexto, ["django", "laravel", "laravel-testing", "vue"])

        self.assertEqual(("laravel-vue", ["django"]), (propuesta.perfil, propuesta.mas))

    def test_descarta_el_perfil_que_trae_una_regla_detectable_ausente(self) -> None:
        propuesta = deteccion.propuesta(self.contexto, ["laravel", "vue"])

        self.assertEqual(("solo-laravel", ["vue"]), (propuesta.perfil, propuesta.mas))

    def test_sin_perfil_que_encaje_propone_solo_las_reglas(self) -> None:
        propuesta = deteccion.propuesta(self.contexto, ["django"])

        self.assertEqual((None, ["django"]), (propuesta.perfil, propuesta.mas))

    def test_la_propuesta_suma_lo_que_requieren_sus_reglas(self) -> None:
        catalogo = {**CATALOGO, "tech/laravel": {**CATALOGO["tech/laravel"], "requiere": ["tech/ux-ui"]},
                    "tech/vue": {**CATALOGO["tech/vue"], "requiere": ["tech/seo"]},
                    "tech/seo": {"requiere": ["tech/accessibility"]}}
        escribir(self.central / "library/catalog.json", json.dumps(catalogo))

        propuesta = deteccion.propuesta(self.contexto, ["laravel", "vue"])

        self.assertEqual(("solo-laravel", ["accessibility", "seo", "ux-ui", "vue"]),
                         (propuesta.perfil, propuesta.mas))

    def test_el_catalogo_admite_detectar_y_rechaza_una_clave_desconocida(self) -> None:
        catalogo = {"tech/x": {"detectar": [{"archivo": "a.json", "dependencia": "b"}, {"archivo": "c", "otra": 1}]}}

        errores = esquema.validar(catalogo, esquema.cargar("catalogo"), "catálogo")

        self.assertEqual(["catálogo.tech/x.detectar[1]: clave desconocida «otra»"], errores)

    def test_el_patron_no_admite_recorrer_todo_el_proyecto(self) -> None:
        errores = esquema.validar({"tech/x": {"detectar": [{"archivo": "**/*.csproj"}]}},
                                  esquema.cargar("catalogo"), "catálogo")

        self.assertEqual(1, len(errores))


class DetectTest(unittest.TestCase):
    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp())
        self.central, self.proyecto = raiz / "central", raiz / "mi-app"
        escribir(self.central / "library/catalog.json", json.dumps(CATALOGO))
        for nombre, perfil in PERFILES.items():
            escribir(self.central / f"profiles/{nombre}.json", json.dumps(perfil))
        config.escribir_toml(self.central / "devkit.toml", {"global": {"destino": str(raiz / "home"), "rutas": []}}, "")
        self.proyecto.mkdir()
        entorno = mock.patch.dict(os.environ, {maquina.VARIABLE_DEL_CENTRAL: "", "XDG_CONFIG_HOME": str(raiz / "xdg")})
        entorno.start()
        self.addCleanup(entorno.stop)

    def detect(self) -> tuple[int, str]:
        salida = io.StringIO()
        with redirect_stdout(salida):
            codigo = cli.main(["--central", str(self.central), "detect", str(self.proyecto)])
        return codigo, salida.getvalue()

    def test_detect_propone_la_entrada_de_devkit_toml(self) -> None:
        escribir(self.proyecto / "composer.json", json.dumps({"require": {"laravel/framework": "^12.0"}}))
        escribir(self.proyecto / "package.json", json.dumps({"dependencies": {"vue": "^3.5"}}))

        codigo, salida = self.detect()

        self.assertEqual(0, codigo)
        self.assertIn("mi-app: detecta laravel y vue.", salida)
        self.assertIn('[proyectos.mi-app]\nmodo = "privado"\nextends = ["solo-laravel"]\nmas = ["vue"]\n', salida)

    def test_detect_sin_stack_conocido_sale_con_1(self) -> None:
        codigo, salida = self.detect()

        self.assertEqual(1, codigo)
        self.assertIn("mi-app: no detecta ninguna regla de la biblioteca.", salida)


if __name__ == "__main__":
    unittest.main()
