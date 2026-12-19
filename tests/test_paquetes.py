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

from test_biblioteca import como_cargada, escribir

from abitech_devkit import biblioteca, config, esquema, modelo, paquetes, plan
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

    def cargar(self, cabecera: str) -> config.Contexto:
        escribir(self.central / "devkit.toml", f'{cabecera}\n[global]\ndestino = "~"\nrutas = []\n')
        return config.cargar(self.central)["contexto"]

    def test_cargar_pone_los_packs_declarados_tras_el_central(self) -> None:
        contexto = self.cargar('paquetes = ["base"]')

        self.assertEqual([self.central.resolve() / "library", self.pack / "library"], contexto.capas("library"))

    def test_sin_paquetes_solo_cuenta_el_central(self) -> None:
        contexto = self.cargar("")

        self.assertEqual([self.central.resolve() / "global"], contexto.capas("global"))

    def test_el_esquema_admite_paquetes_y_rechaza_un_nombre_invalido(self) -> None:
        errores = esquema.validar({"global": {"destino": "~", "rutas": []}, "paquetes": ["base", "Mal Nombre"]}, esquema.cargar("devkit"), "devkit.toml")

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
        self.contexto = config.Contexto(self.central, paquetes=(self.pack,))
        self.configuracion = {
            "global": {"destino": str(self.home), "rutas": ["rules/core", "skills/privada", "settings.json"],
                       "claves_de_ajustes": ["permissions"]},
            "projects": {"demo": {"destino": str(self.proyecto), "modo": "privado", "extends": ["web"]}},
            "contexto": self.contexto}

    def test_la_biblioteca_junta_el_pack_y_el_central(self) -> None:
        mapa = biblioteca.indice(self.contexto)

        self.assertEqual(self.pack / "library/tech/backend/laravel.md", mapa["tech/laravel.md"])

    def test_la_pieza_del_central_pisa_la_del_pack(self) -> None:
        self.assertEqual(self.central / "library/tech/backend/vue.md", biblioteca.indice(self.contexto)["tech/vue.md"])

    def test_la_regla_global_del_central_pisa_la_del_pack(self) -> None:
        escribir(self.central / "global/rules/core/01.md", "de la organización")

        with redirect_stdout(io.StringIO()):
            claude.ejecutar("restaurar", "global", self.configuracion)

        self.assertEqual("de la organización", (self.home / "rules/core/01.md").read_text(encoding="utf-8"))

    def test_el_primer_pack_declarado_pisa_al_siguiente(self) -> None:
        propio = self.pack.parent / "propio"
        escribir(propio / "global/rules/core/01.md", "del pack propio")
        self.configuracion["contexto"] = config.Contexto(self.central, paquetes=(propio, self.pack))

        with redirect_stdout(io.StringIO()):
            claude.ejecutar("restaurar", "global", self.configuracion)

        self.assertEqual("del pack propio", (self.home / "rules/core/01.md").read_text(encoding="utf-8"))

    def test_un_perfil_del_pack_se_hereda(self) -> None:
        self.assertEqual(["laravel", "vue"], biblioteca.eleccion(self.configuracion, "demo")["reglas"])

    def test_el_catalogo_del_pack_cuenta_al_revisar(self) -> None:
        self.configuracion["projects"]["demo"] = {"modo": "privado", "mas": ["vue"]}

        self.assertIn("demo: tech/vue requiere tech/laravel", biblioteca.revisar(como_cargada(self.configuracion)))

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
                         claude.ruta_nueva_en_la_biblioteca(self.contexto, "rules/tech/nueva.md"))

    def test_el_modelo_de_la_base_lee_de_cada_capa(self) -> None:
        base = modelo.de_la_base(self.configuracion)

        self.assertEqual(["core/01.md"], [r.clave for r in base.reglas])
        self.assertEqual(["privada"], [s.nombre for s in base.skills])

    def test_una_regla_del_central_no_tapa_las_demas_del_pack(self) -> None:
        escribir(self.pack / "global/rules/core/02.md", "otra del pack")
        escribir(self.central / "global/rules/core/01.md", "de la organización")

        with redirect_stdout(io.StringIO()):
            claude.ejecutar("restaurar", "global", self.configuracion)
            quedan = claude.ejecutar("estado", "global", self.configuracion)

        self.assertEqual("de la organización", (self.home / "rules/core/01.md").read_text(encoding="utf-8"))
        self.assertEqual("otra del pack", (self.home / "rules/core/02.md").read_text(encoding="utf-8"))
        self.assertFalse(quedan)

    def test_guardar_devuelve_cada_archivo_a_la_capa_de_donde_salio(self) -> None:
        escribir(self.pack / "global/rules/core/02.md", "otra del pack")
        escribir(self.central / "global/rules/core/01.md", "de la organización")
        with redirect_stdout(io.StringIO()):
            claude.ejecutar("restaurar", "global", self.configuracion)
            escribir(self.home / "rules/core/02.md", "editada")
            escribir(self.home / "rules/core/03.md", "nueva")
            claude.ejecutar("guardar", "global", self.configuracion)

        self.assertEqual("editada", (self.pack / "global/rules/core/02.md").read_text(encoding="utf-8"))
        self.assertEqual("nueva", (self.central / "global/rules/core/03.md").read_text(encoding="utf-8"))
        self.assertFalse((self.central / "global/rules/core/02.md").exists())
        self.assertEqual("del pack", (self.pack / "global/rules/core/01.md").read_text(encoding="utf-8"))

    def test_el_modelo_de_la_base_junta_los_archivos_de_las_capas(self) -> None:
        escribir(self.pack / "global/rules/core/02.md", "otra del pack")
        escribir(self.central / "global/rules/core/01.md", "de la organización")

        base = modelo.de_la_base(self.configuracion)

        self.assertEqual({"core/01.md": "de la organización", "core/02.md": "otra del pack"},
                         {r.clave: r.cuerpo for r in base.reglas})

    def test_un_proyecto_compartido_recibe_la_base_de_todas_las_capas(self) -> None:
        escribir(self.pack / "global/rules/core/02.md", "otra del pack")
        escribir(self.central / "global/rules/core/01.md", "de la organización")
        self.configuracion["projects"]["demo"]["modo"] = "compartido"

        with redirect_stdout(io.StringIO()):
            claude.copiar_base(self.configuracion, self.proyecto)

        reglas = self.proyecto / ".claude/rules/core"
        self.assertEqual(["01.md", "02.md"], sorted(p.name for p in reglas.iterdir()))
        self.assertEqual([], claude.base_desfasada(self.configuracion, self.proyecto))

    def test_el_hook_de_commits_sale_de_la_capa_que_lo_tiene(self) -> None:
        self.assertEqual(self.pack / "global", self.contexto.ubicar("global", "hooks/check_commit_message.py"))


class AjustesPorCapasTest(unittest.TestCase):
    """El central suma o pisa claves del `settings.json` del pack sin copiarlo."""

    def setUp(self) -> None:
        raiz = Path(tempfile.mkdtemp()).resolve()
        self.central, self.pack, self.home = raiz / "central", raiz / "pack", raiz / "home"
        self.proyecto = raiz / "proyecto"
        self.home.mkdir()
        self.proyecto.mkdir()
        self.hooks = {"Stop": [{"hooks": [{"type": "command", "command": "python",
                                           "args": ["{CLAUDE_HOME}/hooks/aviso.py"]}]}]}
        escribir(self.pack / "global/hooks/aviso.py", "hook")
        self.ajustes_del_pack = self.pack / "agents/claude/settings.json"
        self.ajustes_del_central = self.central / "agents/claude/settings.json"
        config.escribir_json(self.ajustes_del_pack, {"permissions": {"deny": ["Read(x)"]}, "hooks": self.hooks})
        self.plugins = {"diseno@mercado": True}
        config.escribir_json(self.ajustes_del_central, {"enabledPlugins": self.plugins})
        self.configuracion = {
            "global": {"destino": str(self.home), "rutas": ["hooks"],
                       "claves_de_ajustes": ["permissions", "hooks", "enabledPlugins"]},
            "projects": {"demo": {"destino": str(self.proyecto), "modo": "compartido"}},
            "contexto": config.Contexto(self.central, paquetes=(self.pack,))}

    def restaurar(self) -> dict:
        with redirect_stdout(io.StringIO()):
            claude.ejecutar("restaurar", "global", self.configuracion)
        return config.leer_json(self.home / "settings.json")

    def test_la_clave_del_central_se_suma_a_las_del_pack(self) -> None:
        ajustes = self.restaurar()

        self.assertEqual({"deny": ["Read(x)"]}, ajustes["permissions"])
        self.assertEqual(self.plugins, ajustes["enabledPlugins"])
        self.assertIn("hooks", ajustes)

    def test_la_clave_del_central_pisa_la_del_pack(self) -> None:
        config.escribir_json(self.ajustes_del_central, {"permissions": {"deny": ["Read(y)"]}})

        self.assertEqual({"deny": ["Read(y)"]}, self.restaurar()["permissions"])

    def test_tras_restaurar_no_quedan_diferencias(self) -> None:
        self.restaurar()

        with redirect_stdout(io.StringIO()):
            self.assertFalse(claude.ejecutar("estado", "global", self.configuracion))

    def test_guardar_lleva_cada_clave_a_la_capa_que_la_trae(self) -> None:
        ajustes = self.restaurar()
        ajustes["enabledPlugins"] = {"otro@mercado": True}
        ajustes["permissions"] = {"deny": ["Read(z)"]}
        config.escribir_json(self.home / "settings.json", ajustes)
        with redirect_stdout(io.StringIO()):
            claude.ejecutar("guardar", "global", self.configuracion)

        self.assertEqual({"enabledPlugins": {"otro@mercado": True}}, config.leer_json(self.ajustes_del_central))
        self.assertEqual({"permissions": {"deny": ["Read(z)"]}, "hooks": self.hooks},
                         config.leer_json(self.ajustes_del_pack))

    def test_guardar_sin_cambios_no_escribe_en_el_pack(self) -> None:
        self.restaurar()

        self.assertEqual([], [ruta for _, ruta in plan.guardados(self.configuracion, "global")])

    def test_el_compartido_recibe_los_hooks_del_pack_y_los_plugins_del_central(self) -> None:
        claude.copiar_base(self.configuracion, self.proyecto)
        ajustes = config.leer_json(self.proyecto / ".claude/settings.json")

        self.assertEqual(self.plugins, ajustes["enabledPlugins"])
        self.assertIn("hooks", ajustes)

    def test_check_revisa_los_hooks_de_la_capa_que_los_trae(self) -> None:
        self.hooks["Stop"][0]["hooks"][0]["args"] = ["{CLAUDE_HOME}/hooks/falta.py"]
        config.escribir_json(self.ajustes_del_pack, {"hooks": self.hooks})

        with redirect_stdout(io.StringIO()) as salida:
            self.assertTrue(claude.validar_base(self.configuracion))

        self.assertIn("hooks/falta.py, que no existe", salida.getvalue())


class CopiaInstaladaTest(unittest.TestCase):
    def test_un_pack_bajo_site_packages_es_copia_instalada(self) -> None:
        self.assertTrue(paquetes.es_copia_instalada(Path(sysconfig.get_paths()["purelib"]) / "pack/x"))

    def test_un_pack_editable_vive_fuera_de_site_packages(self) -> None:
        self.assertFalse(paquetes.es_copia_instalada(Path(tempfile.mkdtemp())))


class RevisionDeUnPackTest(Registro):
    """Un pack suma avisos propios a cada regla que valida `check`."""

    def setUp(self) -> None:
        self.raiz = Path(tempfile.mkdtemp()).resolve()
        self.proyecto = self.raiz / "proyecto"
        escribir(self.raiz / "pack/global/rules/core/00.md", "# Conducta\n")
        escribir(self.proyecto / ".claude/rules/project/dominio.md", "---\npaths:\n  - \"*.md\"\n---\n\n# Dominio\n")
        escribir(self.proyecto / "LEEME.md", "")

        def revisar_regla(relativa: str, texto: str) -> list[str]:
            return [f"revisada {relativa}"] if texto.startswith(("#", "---")) else []

        self.registrar(pack("acme", self.raiz / "pack", revisar_regla=revisar_regla), pack("otro", self.raiz / "otro"))
        self.configuracion = {"global": {"destino": str(self.raiz / "home"), "rutas": ["rules/core"]},
                              "paquetes": ["acme", "otro"],
                              "projects": {"demo": {"destino": str(self.proyecto), "modo": "privado"}},
                              "contexto": config.Contexto(self.raiz / "central", (), (self.raiz / "pack",))}

    def salida_de(self, validar) -> str:
        salida = io.StringIO()
        with redirect_stdout(salida):
            validar()
        return salida.getvalue()

    def test_revisa_las_reglas_del_proyecto(self) -> None:
        salida = self.salida_de(lambda: claude.validar(self.configuracion, "demo"))

        self.assertIn("dominio.md: revisada rules/project/dominio.md", salida)

    def test_revisa_las_reglas_de_la_base(self) -> None:
        salida = self.salida_de(lambda: claude.validar_base(self.configuracion))

        self.assertIn("00.md: revisada rules/core/00.md", salida)

    def test_un_pack_no_declarado_no_revisa(self) -> None:
        self.configuracion["paquetes"] = ["otro"]

        salida = self.salida_de(lambda: claude.validar(self.configuracion, "demo"))

        self.assertNotIn("revisada", salida)


if __name__ == "__main__":
    unittest.main()
