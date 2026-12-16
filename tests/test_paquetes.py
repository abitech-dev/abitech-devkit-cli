import io
import sys
import sysconfig
import tempfile
import unittest
from contextlib import redirect_stdout
from importlib.metadata import EntryPoint
from pathlib import Path
from types import ModuleType
from unittest import mock

from test_eleccion import escribir

from abitech_devkit import biblioteca, config, esquema, modelo, paquetes
from abitech_devkit.adaptadores import claude
from abitech_devkit.errores import DevkitError

GRUPO = "devkit.packs"


def pack(nombre: str, raiz: Path, **atributos) -> EntryPoint:
    """Un pack falso registrado como módulo importable."""
    modulo = ModuleType(f"pack_falso_{nombre}")
    contrato = {"NOMBRE": nombre, "API_VERSION": paquetes.API_VERSION, "RAIZ": raiz}
    for clave, valor in {**contrato, **atributos}.items():
        if valor is not None:
            setattr(modulo, clave, valor)
    sys.modules[modulo.__name__] = modulo
    return EntryPoint(name=nombre, value=modulo.__name__, group=GRUPO)


class Registro(unittest.TestCase):
    def registrar(self, *puntos: EntryPoint) -> None:
        parche = mock.patch.object(paquetes, "entry_points", return_value=list(puntos))
        parche.start()
        self.addCleanup(parche.stop)


class DescubrimientoDePacksTest(Registro):
    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp())

    def test_un_pack_declarado_aporta_su_raiz(self) -> None:
        self.registrar(pack("base", self.raiz))

        self.assertEqual([self.raiz], paquetes.raices(["base"]))

    def test_un_pack_instalado_y_no_declarado_no_aporta_nada(self) -> None:
        self.registrar(pack("base", self.raiz))

        self.assertEqual([], paquetes.raices([]))

    def test_un_pack_declarado_y_no_instalado_lista_los_instalados(self) -> None:
        self.registrar(pack("base", self.raiz))

        with self.assertRaisesRegex(DevkitError, "otro.*base"):
            paquetes.raices(["otro"])

    def test_rechaza_un_pack_de_otra_version_del_contrato(self) -> None:
        self.registrar(pack("base", self.raiz, API_VERSION=2))

        with self.assertRaisesRegex(DevkitError, "versión 2"):
            paquetes.raices(["base"])

    def test_rechaza_un_pack_sin_raiz(self) -> None:
        self.registrar(pack("base", self.raiz, RAIZ=None))

        with self.assertRaisesRegex(DevkitError, "RAIZ"):
            paquetes.raices(["base"])

    def test_rechaza_un_nombre_que_no_coincide_con_el_registro(self) -> None:
        self.registrar(pack("base", self.raiz, NOMBRE="otro"))

        with self.assertRaisesRegex(DevkitError, "otro"):
            paquetes.raices(["base"])

    def test_dos_paquetes_con_el_mismo_pack_chocan(self) -> None:
        self.registrar(pack("base", self.raiz), pack("base", self.raiz))

        with self.assertRaisesRegex(DevkitError, "Dos paquetes"):
            paquetes.raices(["base"])


class DeclaracionTest(Registro):
    def setUp(self) -> None:
        carpeta = Path(tempfile.mkdtemp())
        self.central, self.pack = carpeta / "central", carpeta / "pack"
        self.registrar(pack("base", self.pack))
        self.addCleanup(config.fijar_raiz, config.RAIZ)

    def cargar(self, cabecera: str) -> dict:
        escribir(self.central / "devkit.toml", f'{cabecera}\n[global]\ndestino = "~"\nrutas = []\n')
        config.fijar_raiz(self.central)
        return config.cargar()

    def test_cargar_pone_los_packs_declarados_tras_el_central(self) -> None:
        self.cargar('paquetes = ["base"]')

        self.assertEqual([self.central.resolve() / "library", self.pack / "library"], config.capas("library"))

    def test_sin_paquetes_solo_cuenta_el_central(self) -> None:
        self.cargar("")

        self.assertEqual([self.central.resolve() / "global"], config.capas("global"))

    def test_el_esquema_admite_paquetes_y_rechaza_un_nombre_invalido(self) -> None:
        errores = esquema.validar({"paquetes": ["base", "Mal Nombre"]}, esquema.cargar("devkit"), "devkit.toml")

        self.assertEqual(1, len(errores))
        self.assertIn("paquetes[1]", errores[0])


class CapasTest(unittest.TestCase):
    """Un pack con la base y la biblioteca, y un central que suma y pisa."""

    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp()).resolve()
        self.central, self.pack, self.home = raiz / "central", raiz / "pack", raiz / "home"
        self.proyecto = raiz / "proyecto"
        self.home.mkdir()
        self.proyecto.mkdir()
        escribir(self.pack / "global/rules/core/01.md", "del pack")
        escribir(self.pack / "global/hooks/check_commit_message.py", "hook")
        escribir(self.central / "global/skills/privada/SKILL.md", "privada")
        config.escribir_json(self.pack / "agents/claude/settings.json", {"permissions": {"deny": ["Read(x)"]}})
        escribir(self.pack / "library/tech/backend/laravel.md", "laravel del pack")
        escribir(self.pack / "library/tech/backend/vue.md", "vue del pack")
        escribir(self.central / "library/tech/backend/vue.md", "vue del central")
        config.escribir_json(self.pack / "library/catalog.json", {"tech/vue": {"requiere": ["tech/laravel"]}})
        config.escribir_json(self.pack / "profiles/web.json", {"reglas": ["laravel", "vue"]})
        for parche in (mock.patch.object(config, "RAIZ", self.central),
                       mock.patch.object(config, "GLOBAL", self.central / "global"),
                       mock.patch.object(config, "BIBLIOTECA", self.central / "library"),
                       mock.patch.object(config, "PERFILES", self.central / "profiles"),
                       mock.patch.object(config, "AGENTES", self.central / "agents"),
                       mock.patch.object(config, "PAQUETES", [self.pack])):
            parche.start()
        self.addCleanup(mock.patch.stopall)
        self.configuracion = {
            "global": {"destino": str(self.home), "rutas": ["rules/core", "skills/privada", "settings.json"],
                       "claves_de_ajustes": ["permissions"]},
            "projects": {"demo": {"destino": str(self.proyecto), "modo": "privado", "extends": ["web"]}}}

    def test_la_biblioteca_junta_el_pack_y_el_central(self) -> None:
        mapa = biblioteca.indice()

        self.assertEqual(self.pack / "library/tech/backend/laravel.md", mapa["tech/laravel.md"])

    def test_la_pieza_del_central_pisa_la_del_pack(self) -> None:
        self.assertEqual(self.central / "library/tech/backend/vue.md", biblioteca.indice()["tech/vue.md"])

    def test_un_perfil_del_pack_se_hereda(self) -> None:
        self.assertEqual(["laravel", "vue"], biblioteca.eleccion(self.configuracion, "demo")["reglas"])

    def test_el_catalogo_del_pack_cuenta_al_revisar(self) -> None:
        self.configuracion["projects"]["demo"] = {"modo": "privado", "mas": ["vue"]}

        self.assertIn("demo: tech/vue requiere tech/laravel", biblioteca.revisar(self.configuracion))

    def test_restaurar_global_junta_las_rutas_del_pack_y_del_central(self) -> None:
        with redirect_stdout(io.StringIO()):
            claude.ejecutar("restaurar", "global", self.configuracion)
            quedan = claude.ejecutar("estado", "global", self.configuracion)

        self.assertEqual("del pack", (self.home / "rules/core/01.md").read_text(encoding="utf-8"))
        self.assertEqual("privada", (self.home / "skills/privada/SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual({"deny": ["Read(x)"]}, config.leer_json(self.home / "settings.json")["permissions"])
        self.assertFalse(quedan)

    def test_guardar_global_devuelve_lo_editado_a_su_capa(self) -> None:
        with redirect_stdout(io.StringIO()):
            claude.ejecutar("restaurar", "global", self.configuracion)
            escribir(self.home / "rules/core/01.md", "editada")
            claude.ejecutar("guardar", "global", self.configuracion)

        self.assertEqual("editada", (self.pack / "global/rules/core/01.md").read_text(encoding="utf-8"))
        self.assertFalse((self.central / "global/rules/core").exists())

    def test_una_regla_nueva_de_un_proyecto_se_guarda_en_el_central(self) -> None:
        self.assertEqual(self.central / "library/tech/nueva.md",
                         claude.ruta_nueva_en_la_biblioteca("rules/tech/nueva.md"))

    def test_el_modelo_de_la_base_lee_de_cada_capa(self) -> None:
        base = modelo.de_la_base(self.configuracion)

        self.assertEqual(["core/01.md"], [r.clave for r in base.reglas])
        self.assertEqual(["privada"], [s.nombre for s in base.skills])

    def test_el_hook_de_commits_sale_de_la_capa_que_lo_tiene(self) -> None:
        self.assertEqual(self.pack / "global", config.ubicar("global", "hooks/check_commit_message.py"))


class CopiaInstaladaTest(unittest.TestCase):
    def test_un_pack_bajo_site_packages_es_copia_instalada(self) -> None:
        self.assertTrue(paquetes.es_copia_instalada(Path(sysconfig.get_paths()["purelib"]) / "pack/x"))

    def test_un_pack_editable_vive_fuera_de_site_packages(self) -> None:
        self.assertFalse(paquetes.es_copia_instalada(Path(tempfile.mkdtemp())))


if __name__ == "__main__":
    unittest.main()
